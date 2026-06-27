# main.py
from agent import Agent

def run_interactive_cli():
    print("Secure Agent Initialized. Type 'exit' to quit.\n")
    agent = Agent()
    
    while True:
        user_text = input("User: ")
        if user_text.lower() == "exit":
            break
            
        # Run the agent turn
        response = agent.next(user_text)
        print(f"Agent: {response['message']}\n")

if __name__ == "__main__":
    run_interactive_cli()