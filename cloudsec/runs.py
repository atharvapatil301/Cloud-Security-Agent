"""Starting the agent on a case, finding the request that is waiting, and answering it. The review
screen uses these functions."""
from langgraph.types import Command

from cloudsec import cloud
from cloudsec.agent import case_message


def settings(case_id):
    """Each case is its own thread. The tools get the case id from the config."""
    return {"configurable": {"thread_id": case_id, "case_id": case_id}, "recursion_limit": 60}


def start_case(agent, case_id):
    """Start the agent on a case. Returns False if it was already started."""
    if agent.get_state(settings(case_id)).values:
        return False
    case = cloud.get_alert(case_id)
    agent.invoke({"messages": [case_message(case)], "case": case}, settings(case_id))
    return True


def waiting(agent, case_id):
    """The request that is waiting for the reviewer, or None."""
    case_state = agent.get_state(settings(case_id))
    if case_state.interrupts:
        return case_state.interrupts[0]
    return None



def answer_case(agent, case_id, interrupt_id, decision):
    """Give the agent the reviewer's decision, but only if the request they saw is still waiting. Returns
    True if the agent was resumed, and False if it was not."""

    current = waiting(agent, case_id)
    if not current or current.id != interrupt_id:
        return False
    agent.invoke(Command(resume=decision), settings(case_id))

    return True