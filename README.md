# LangGraph Study Planner

A small test of [LangGraph](https://github.com/langchain-ai/langgraph). It plans my final exam week, shows me the plan and waits for my answer. If I type a course name, it gives that course more time and plans again.

There is no AI model in it. I wanted to understand only the flow that LangGraph manages.

## How it works

```mermaid
graph TD
    new_plan[new_plan: open an empty plan] --> study_block[study_block: give 2 hours to one course]
    study_block -->|day is not full| study_block
    study_block -->|day is full| next_day[next_day: go to the next day]
    next_day -->|exams left| study_block
    next_day -->|no exams left| ask_me[ask_me: stop and ask me]
    ask_me -->|course name| new_plan
    ask_me -->|ok| done[done]
```

A course gets a higher score if it is hard, if the midterm grade is low or if the exam is close. The score goes down as the course gets more hours.

## Run it

```bash
pip install -r requirements.txt
python planner.py
```

Change the exam dates, grades and difficulty in the `MY INPUT` part at the top of `planner.py`.

## Notes

What worked, what did not work and what I think: [docs/langgraph.md](docs/langgraph.md)

Claude helped me with the code. I chose the idea and the inputs, found the problem in the first plan and ran the experiments.
