
import os
from langchain_groq import ChatGroq
from langchain.prompts import PromptTemplate

llm = ChatGroq(
    model="llama3-70b-8192",
    temperature=0.3,
    max_tokens=500,
)


prompt_template = PromptTemplate.from_template(
    "List {n} cooking/meal titles for {cuisine} cuisine (name only)."
)


print("=" * 60)
print("MANUAL FORMAT + INVOKE")
print("=" * 60)

prompt = prompt_template.format(n=3, cuisine="italian")
response = llm.invoke(prompt)
print(f"Prompt: {prompt}")
print(f"\nResponse:\n{response.content}\n")


print("=" * 60)
print("CHAIN WITH PIPE OPERATOR (|)")
print("=" * 60)

chain = prompt_template | llm

response = chain.invoke({
    "n": 5,
    "cuisine": "Italian",
})

print("\nPrompt: List 5 cooking/meal titles for Italian cuisine (name only).")
print("\nResponse:")
print(response.content)


print("\n" + "=" * 60)
print("TRY WITH DIFFERENT CUISINES")
print("=" * 60)

for cuisine in ["Japanese", "Tunisian", "Mexican"]:
    resp = chain.invoke({"n": 3, "cuisine": cuisine})
    print(f"\n{cuisine} (3 meals):\n{resp.content}")
