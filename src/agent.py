
from typing import TypedDict, Any

from langgraph.graph import StateGraph, START, END

from src.llm import get_llm
from src.sql_generator import generate_sql
from src.sql_validator import validate_sql
from src.database import get_olist_connection

MAX_RETRIES = 2
MAX_RESULT_ROWS_FOR_LLM = 50


# ==================================================
# 1. DEFINE AGENT STATE
# ==================================================

class AgentState(TypedDict, total=False):
    question: str
    sql: str
    validated_sql: str
    result: Any
    answer: str
    error: str
    retry_count: int
    correction_hint: str


# ==================================================
# 2. GENERATE SQL NODE
# ==================================================

def generate_sql_node(state: AgentState):

    print("\nGenerating SQL...")

    question = state["question"]
    correction_hint = state.get("correction_hint", "")

    if correction_hint:
        question = f"""
Original business question:
{question}

The previous SQL attempt failed.

Error details:
{correction_hint}

Generate a corrected DuckDB SQL query.
Preserve the original business intent.
Return only SQL.
"""

    try:
        sql = generate_sql(question)

        if not sql:
            raise ValueError("SQL generator returned an empty response.")

        sql = sql.strip()

        if sql.upper().startswith("CANNOT_ANSWER:"):
            return {
                "answer": sql.replace("CANNOT_ANSWER:", "").strip(),
                "sql": "",
                "validated_sql": "",
                "error": ""
            }

        print("\nGenerated SQL:")
        print(sql)

        return {
            "sql": sql,
            "validated_sql": "",
            "error": "",
            "correction_hint": ""
        }

    except Exception as error:

        print("\nSQL generation error:", error)

        return {
            "error": str(error),
            "correction_hint": str(error),
            "retry_count": state.get("retry_count", 0) + 1
        }


# ==================================================
# 3. VALIDATE SQL NODE
# ==================================================

def validate_sql_node(state: AgentState):

    print("\nValidating SQL...")

    try:
        validated_sql = validate_sql(state["sql"])

        print("SQL validation successful.")

        return {
            "validated_sql": validated_sql,
            "error": "",
            "correction_hint": ""
        }

    except Exception as error:

        print("\nSQL validation error:", error)

        return {
            "error": str(error),
            "correction_hint": str(error),
            "retry_count": state.get("retry_count", 0) + 1
        }


# ==================================================
# 4. EXECUTE SQL NODE
# ==================================================

def execute_sql_node(state: AgentState):

    print("\nExecuting SQL...")

    con = None

    try:
        con = get_olist_connection(read_only=True)

        result = con.execute(
            state["validated_sql"]
        ).fetchdf()

        print("SQL execution successful.")
        print("Result shape:", result.shape)

        return {
            "result": result,
            "error": "",
            "correction_hint": ""
        }

    except Exception as error:

        print("\nSQL execution error:", error)

        return {
            "error": str(error),
            "correction_hint": str(error),
            "retry_count": state.get("retry_count", 0) + 1
        }

    finally:
        if con is not None:
            con.close()


# ==================================================
# 5. GENERATE BUSINESS ANSWER NODE
# ==================================================

def generate_answer_node(state: AgentState):

    print("\nGenerating business explanation...")

    result = state.get("result")

    if result is None or result.empty:
        return {
            "answer": "No matching records were found."
        }

    try:
        llm = get_llm()

        result_text = result.head(
            MAX_RESULT_ROWS_FOR_LLM
        ).to_string(index=False)

        sample_note = (
            f"Total returned rows: {len(result)}. "
            f"Displayed rows: "
            f"{min(len(result), MAX_RESULT_ROWS_FOR_LLM)}."
        )

        prompt = f"""
You are a professional Retail Business Intelligence Analyst.

USER QUESTION:
{state['question']}

EXECUTED SQL:
{state['validated_sql']}

QUERY RESULTS:
{result_text}

RESULT INFORMATION:
{sample_note}

INSTRUCTIONS:
1. Answer the original question directly.
2. Highlight important business findings.
3. Include relevant numerical values.
4. Do not invent facts or numbers.
5. Never assume a currency symbol.
6. Do not claim causation from descriptive data.
7. Mention that the results are sampled if more than
   {MAX_RESULT_ROWS_FOR_LLM} rows were returned.
8. Keep the answer concise and professional.

BUSINESS ANSWER:
"""

        response = llm.invoke(prompt)

        return {
            "answer": response.content.strip(),
            "error": ""
        }

    except Exception as error:

        print("\nBusiness answer generation error:", error)

        return {
            "answer": (
                "The SQL query executed successfully, but "
                "the business explanation could not be generated."
            ),
            "error": str(error)
        }


# ==================================================
# 6. ERROR HANDLING NODE
# ==================================================

def finish_error_node(state: AgentState):

    return {
        "answer": (
            "I could not complete your query after "
            f"{MAX_RETRIES} correction attempts.\n\n"
            f"Last error: {state.get('error', 'Unknown error')}"
        )
    }


# ==================================================
# 7. CONDITIONAL ROUTING
# ==================================================

def route_after_generation(state: AgentState):

    if state.get("answer"):
        return "finish"

    if state.get("error"):
        if state.get("retry_count", 0) <= MAX_RETRIES:
            return "retry"
        return "fail"

    return "validate"


def route_after_validation(state: AgentState):

    if state.get("error"):
        if state.get("retry_count", 0) <= MAX_RETRIES:
            return "retry"
        return "fail"

    return "execute"


def route_after_execution(state: AgentState):

    if state.get("error"):
        if state.get("retry_count", 0) <= MAX_RETRIES:
            return "retry"
        return "fail"

    return "answer"


# ==================================================
# 8. BUILD LANGGRAPH WORKFLOW
# ==================================================

def build_agent():

    workflow = StateGraph(AgentState)

    workflow.add_node("generate_sql", generate_sql_node)
    workflow.add_node("validate_sql", validate_sql_node)
    workflow.add_node("execute_sql", execute_sql_node)
    workflow.add_node("generate_answer", generate_answer_node)
    workflow.add_node("finish_error", finish_error_node)

    workflow.add_edge(START, "generate_sql")

    workflow.add_conditional_edges(
        "generate_sql",
        route_after_generation,
        {
            "validate": "validate_sql",
            "retry": "generate_sql",
            "fail": "finish_error",
            "finish": END
        }
    )

    workflow.add_conditional_edges(
        "validate_sql",
        route_after_validation,
        {
            "execute": "execute_sql",
            "retry": "generate_sql",
            "fail": "finish_error"
        }
    )

    workflow.add_conditional_edges(
        "execute_sql",
        route_after_execution,
        {
            "answer": "generate_answer",
            "retry": "generate_sql",
            "fail": "finish_error"
        }
    )

    workflow.add_edge("generate_answer", END)
    workflow.add_edge("finish_error", END)

    return workflow.compile()


# ==================================================
# 9. INITIALIZE AGENT
# ==================================================

agent = build_agent()


# ==================================================
# 10. PUBLIC AGENT FUNCTION
# ==================================================

def ask_agent(question: str):

    if not question or not question.strip():
        raise ValueError("Please enter a business question.")

    initial_state = {
        "question": question.strip(),
        "retry_count": 0,
        "error": "",
        "correction_hint": ""
    }

    response = agent.invoke(
        initial_state,
        config={"recursion_limit": 20}
    )

    return {
        "question": question,
        "sql": (
            response.get("validated_sql")
            or response.get("sql")
            or None
        ),
        "result": response.get("result"),
        "answer": response.get("answer"),
        "error": response.get("error") or None
    }


# ==================================================
# 11. TEST AGENT
# ==================================================

if __name__ == "__main__":

    question = "Which are the top 10 product categories by total revenue?"

    response = ask_agent(question)

    print("\n" + "=" * 60)
    print("RETAIL BI AGENT RESPONSE")
    print("=" * 60)

    print("\nQuestion:")
    print(response["question"])

    print("\nGenerated SQL:")
    print(response["sql"])

    print("\nBusiness Answer:")
    print(response["answer"])

    print("\nQuery Results:")
    if response["result"] is not None:
        print(response["result"].head(10))

    if response["error"]:
        print("\nError:")
        print(response["error"])
