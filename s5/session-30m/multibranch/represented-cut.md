---
qualia: writeup
---

# A represented-voter cut for converging support events

Let $$P\to T$$ be a support event adding a nonempty set $$X$$ to one ballot, and let $$Q\to T$$ be another support event adding a nonempty set $$Y$$ to one ballot. Ballots may already contain members of their support set. Let all committees have size $$k$$, and suppose every JR committee at $$Q$$ contains $$Y$$. If $$W$$ is a JR committee at $$P$$ containing $$X$$ and $$|X\cup Y|>k$$, then the voter changed in $$Q\to T$$ is unrepresented by $$W$$ at $$Q$$ and becomes represented by $$W$$ at $$T$$.

Indeed, support-event persistence implies that $$W$$ is JR at $$T$$. Since $$W$$ has only $$k$$ seats and contains $$X$$, it cannot contain $$Y$$; the assumption about $$Q$$ therefore implies that $$W$$ is not JR at $$Q$$. If the voter changing between $$Q$$ and $$T$$ were represented by $$W$$ at both profiles, represented-voter invariance would give identical JR status at those profiles. If the voter were unrepresented at both, adding approvals could only increase each candidate's count among unrepresented approvers, so a JR violation at $$Q$$ would remain a violation at $$T$$. The remaining possibility is that the voter is unrepresented at $$Q$$ and represented at $$T$$. Thus at least one newly approved candidate in $$Y$$ belongs to $$W$$.

This necessary condition applies to the full set of JR committees, irrespective of which committees a rule selects. It excludes neither multi-step forced sets nor a contradiction caused by other events. [[claim:C-2f15d0f9d72c]] [[claim:C-cea363ba0ea0]]
