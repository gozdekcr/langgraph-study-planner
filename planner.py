from datetime import date, timedelta
from typing import Literal, TypedDict

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command, interrupt

# ---------- MY INPUT ----------
FIRST_DAY = date(2026, 12, 26)
HOURS_PER_DAY = 8
BLOCK = 2  # one study block, in hours
SPECIAL_DAYS = {}  # busy days with fewer hours (at least 2), like {date(2026, 12, 27): 4}

# name: (exam date, midterm grade, difficulty for me from 1 to 5)
COURSES = {
    "Differential Equations": (date(2027, 1, 5), 75, 5),
    "Digital Logic Design": (date(2026, 12, 30), 60, 4),
    "Discrete Math": (date(2027, 1, 7), 82, 4),
    "DSA": (date(2027, 1, 4), 90, 4),
    "General Chemistry": (date(2027, 1, 28), 65, 3),
    "Turkish": (date(2026, 12, 31), 70, 2),
}
# ------------------------------


# State: the notebook that every node reads and updates
class State(TypedDict):
    boost: dict  # courses I asked for more time on
    hours: dict  # hours given to each course so far
    day: date
    hours_today: int
    plan: list  # (day, course) study blocks
    approved: bool


def open_courses(day):
    """Courses whose exam is still ahead on this day."""
    return [name for name, (exam, _, _) in COURSES.items() if exam > day]


# Node 1: start with an empty plan
def new_plan(state: State):
    return {
        "hours": {name: 0 for name in COURSES},
        "day": FIRST_DAY,
        "hours_today": 0,
        "plan": [],
    }


# Node 2: give one block to the course with the highest score
def study_block(state: State):
    day = state["day"]

    def score(name):
        exam, grade, difficulty = COURSES[name]
        # Hard course or low grade: score goes up. Even a grade of 100 gets some time.
        weight = difficulty * (150 - grade) * state["boost"].get(name, 1)
        # Exam is close: score goes up. Already studied a lot: score goes down.
        return weight / ((exam - day).days * (state["hours"][name] + BLOCK))

    course = max(open_courses(day), key=score)
    return {
        "hours": {**state["hours"], course: state["hours"][course] + BLOCK},
        "hours_today": state["hours_today"] + BLOCK,
        "plan": state["plan"] + [(day, course)],
    }


# Node 3: the day is full, go to the next one
def next_day(state: State):
    return {"day": state["day"] + timedelta(days=1), "hours_today": 0}


# Node 4: show me the plan and wait for my answer
def ask_me(state: State):
    answer = interrupt(state["plan"]).strip().lower()
    if answer == "ok":
        return {"approved": True}
    for name in COURSES:
        if answer and answer in name.lower():
            old = state["boost"].get(name, 1)
            return {"boost": {**state["boost"], name: old * 2}}
    return {"approved": False}  # not understood: plan again and ask again


# Routers: look at the state and decide where to go next
def after_block(state: State) -> Literal["study_block", "next_day"]:
    limit = SPECIAL_DAYS.get(state["day"], HOURS_PER_DAY)
    return "study_block" if state["hours_today"] < limit else "next_day"


def after_day(state: State) -> Literal["study_block", "ask_me"]:
    return "study_block" if open_courses(state["day"]) else "ask_me"


def after_answer(state: State) -> Literal["new_plan", "__end__"]:
    return END if state["approved"] else "new_plan"


graph = StateGraph(State)
for node in (new_plan, study_block, next_day, ask_me):
    graph.add_node(node)
graph.add_edge(START, "new_plan")
graph.add_edge("new_plan", "study_block")
graph.add_conditional_edges("study_block", after_block)
graph.add_conditional_edges("next_day", after_day)
graph.add_conditional_edges("ask_me", after_answer)
app = graph.compile(checkpointer=InMemorySaver())


def totals(plan):
    return {name: sum(BLOCK for _, course in plan if course == name) for name in COURSES}


def show(plan, old_plan):
    print("\n--- Plan ---")
    for day in sorted({d for d, _ in plan}):
        today = totals([block for block in plan if block[0] == day])
        text = ", ".join(f"{name} {hours}h" for name, hours in today.items() if hours)
        print(day.strftime("%d %b %a"), "|", text)
    print("--- Total ---")
    old = totals(old_plan or plan)
    for name, hours in totals(plan).items():
        change = hours - old[name]
        print(f"{name}: {hours}h" + (f" ({change:+}h)" if change else ""))


if __name__ == "__main__":
    config = {"configurable": {"thread_id": "finals"}}
    result = app.invoke({"boost": {}, "approved": False}, config)
    plan = None
    while "__interrupt__" in result:
        old_plan, plan = plan, result["__interrupt__"][0].value
        show(plan, old_plan)
        answer = input("\nOK? Type 'ok', or a course name to give it more time: ")
        result = app.invoke(Command(resume=answer), config)
    print("Plan approved. Good luck!")
