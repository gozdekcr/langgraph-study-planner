# langchain-ai/langgraph

**Repo:** https://github.com/langchain-ai/langgraph (MIT license)
**What I did with it:** installed it, ran it with my real exam dates and broke it on purpose

## What I did

I built a study planner for my final exams. LangGraph runs the steps, goes back when needed, and stops to ask me if the plan is OK. The official quickstart needs an Anthropic API key, so I tested the flow without an AI model.

## What did not work

1. **The first plan made no sense.** It gave Differential Equations only 2 hours because my midterm grade was 100, and asking for more time changed nothing. This was a problem in our scoring rule, not in LangGraph. A tool can run correctly and still give a bad result.
2. **Without a checkpointer it fails late.** I removed the checkpointer. The plan was still shown, but the program crashed after I typed `ok`, because it did not remember where it had stopped.
3. **A missing edge gives no error.** I removed the edge after the first step. There was no plan and no question, only "Plan approved. Good luck!". LangGraph ended the flow silently, and our code printed the message without checking the plan.

The third one is the most dangerous for me. In the second one I at least see a plan and an error. Here everything looks fine, but nothing happened.

## What I learned

At first I did not understand what LangGraph really did. Now I think of it like a butler: the steps know how to do their own job, and LangGraph decides what happens in which order. In a real agent, some of these steps would be an AI model.

## What I think

I would not use it in my current projects. It was not necessary for this planner either, a simple Python loop would be enough. It can be useful for long, planned work with many layers and files.

I also do not think I will follow the plan. I usually study whatever I feel like at that moment. The tool worked, but it does not fit the way I study.
