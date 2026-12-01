from agent import run_agent

print("==================================================")
print("   CUSTOM ReAct ENGINE: Reason + Act + Observe + Reflect")
print("==================================================")
print("Tools: Calculator | Weather")
print("Exit likhne se band hoga")
print("==================================================")

while True:
    q = input("\nYou: ").strip()
    if q.lower() == "exit":
        print("Allah Hafiz!")
        break
    if q == "":
        continue
    run_agent(q)  # Bas yehi, dobara Agent: print nahi karna