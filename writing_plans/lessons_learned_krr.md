# lessons

- When using a monotonic reasoner there must be a way to clear inferred data as the self-adaptation problem is not monotonic, that is, a fact inferred in reasoning step $t_k$ does not necessarily hold on reasoning step $t_{k+1}$
    - Possible ways to deal with this:
        - MROS/Metacontrol: monotonic reasoning + procedurally deleting facts in $t_{k-1}$ before reasoning step $t_{k}$
        - ROSA: virtualized inferred data. TypeDB virtualizes inferred data, that is, it does not store inferred facts back into the knowledge base. Easing knowledge management
        - PLANTA: virtualized inferred data. PDDL planner doesn't store any data as it doesn't have a KB. PlanSys2 in the other hand stores the inferred data to make future planning faster. However, our proposed derived predicates evaluation algorithm reevaluates derived predicates when facts it depends upon are modified, resulting in equivalent of "virtualized inference". The heavy work is delated to PlanSys2, so the knowledge management burden is offloaded from the person writing the PDDL formulations
        - TacticalRetreat: procedurally managed

- Open-world vs closed-world:
    - MROS/Metacontrol/Owl: Open world
    - ROSA/TypeDB: Closed world
