
import os
from langchain_groq import ChatGroq
from langchain.prompts import PromptTemplate
from langchain.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field


llm = ChatGroq(
    model="llama3-70b-8192",
    temperature=0.3,
    max_tokens=500,
)


class Movie(BaseModel):
    title: str = Field(description="The title of the movie.")
    genre: list[str] = Field(description="The genre(s) of the movie.")
    year: int = Field(description="The year the movie was released.")



parser = PydanticOutputParser(pydantic_object=Movie)


prompt_template_text = """
Response with a movie recommendation based on the query:

{format_instructions}

{query}
"""

format_instructions = parser.get_format_instructions()

prompt_template = PromptTemplate(
    template=prompt_template_text,
    input_variables=["query"],
    partial_variables={"format_instructions": format_instructions},
)


print("=" * 60)
print("METHOD 1: MANUAL INVOKE + PARSE")
print("=" * 60)

prompt = prompt_template.format(query="A 90s movie with Nicolas Cage.")
text_output = llm.invoke(prompt)
print("Raw LLM output (JSON):")
print(text_output.content)

parsed_output = parser.parse(text_output.content)
print(f"\nParsed output: {parsed_output}")
print(f"  Title : {parsed_output.title}")
print(f"  Genre : {parsed_output.genre}")
print(f"  Year  : {parsed_output.year}")


print("\n" + "=" * 60)
print("METHOD 2: LCEL CHAIN (prompt | llm | parser)")
print("=" * 60)

chain = prompt_template | llm | parser

queries = [
    "A 90s movie with Nicolas Cage.",
    "A recent sci-fi film set in space.",
    "A classic Tunisian or Arabic cinema film.",
]

for query in queries:
    response = chain.invoke({"query": query})
    print(f"\nQuery : {query}")
    print(f"Result: {response.title} ({response.year}) — {', '.join(response.genre)}")
