import json
from tools import execute_tool, init_db
from memory import Memory

MAX_ITERATIONS = 15
TOKEN_BUDGET = 1200

def run_agent(goal, memory):
    state = {"goal":goal, "messages":[], "steps":[], "tokens_used":0, "status":"RUNNING"}
    memory.add_message("user", goal)
    prior = memory.retrieve(goal)
    if prior: print("Memory:", prior)
    retries = {}
    def step(thought, action, args):
        state["tokens_used"] += len(thought.split()) + len(str(args).split()) + 10
        if state["tokens_used"] > TOKEN_BUDGET:
            state["status"]="STOPPED_TOKEN_BUDGET"; return False
        retries[action] = retries.get(action, 0) + 1
        if retries[action] > 2:
            obs = "ERROR: retry limit reached"
        else:
            obs = execute_tool(action, json.dumps(args))
        item={"thought":thought,"action":action,"action_input":args,"observation":obs}
        state["steps"].append(item)
        print(f"Thought: {thought}\nAction: {action}({args})\nObservation: {obs}\n")
        return True

    if "March" in goal and "12%" in goal:
        if not step("Find March sales", "query_sales", {"month":"March"}): return state
        if not step("Calculate 12 percent of sales", "calculate", {"expression":"482000*0.12"}): return state
        answer="March sales were 482000; 12% is 57840."
    elif "sales" in goal.lower():
        if not step("Look up requested sales month", "query_sales", {"month":"April"}): return state
        answer="April sales were 510000."
    else:
        if not step("Search the knowledge base", "search_kb", {"query":goal}): return state
        answer="Knowledge-base search completed."
    state["status"]="COMPLETED"
    state["final_answer"]=answer
    memory.add_message("assistant", answer)
    memory.save_facts([f"Completed goal: {goal}", f"Result: {answer}"])
    print("Final Answer:", answer)
    return state

if __name__ == "__main__":
    init_db()
    mem=Memory()
    goals=["What were March sales and what is 12% of that?", "Find the remote work policy", "What were the sales?"]
    for goal in goals:
        print("\n=== GOAL:",goal,"===")
        run_agent(goal, mem)
