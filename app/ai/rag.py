from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_chroma import Chroma
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langchain_core.tools import tool
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from typing import TypedDict, Annotated, Literal

from app.ai.embeddings import get_embedding
from app.core.config import settings

@tool
def search_documents(query: str) -> str:
    '''Ищет информацию в загруженных документах пользователя. Используй этот инструмент, когда нужно ответить на вопрос по документам'''

    embedding = get_embedding()

    db = Chroma(
        persist_directory='./chroma_db',
        embedding_function=embedding
    )

    docs = db.similarity_search(query, k=4)

    if not docs:
        return 'Ничего не найдено'

    result = []
    for i, doc in enumerate(docs, start=1):
        result.append(f'Фрагмент: {i}:\n{doc.page_content}')

    return '\n\n'.join(result)

class AgentState(TypedDict):
    messages: Annotated[list, add_messages]

class Ai:
    def __init__(self, api_key: str):
        self.tools = [search_documents]
        self.llm = ChatGroq(
            model=settings.ai,
            temperature=0.1,
            api_key=api_key,
        )

        self.llm_with_tools = self.llm.bind_tools(self.tools)

        self.agent_prompt = ChatPromptTemplate.from_messages([
            ('system', 'Ты помощник по документам пользователя. Если для ответа нужна информация из файлов — вызови search_documents. Если данных достаточно — ответь сразу. Не выдумывай. Если информации нет — так и скажи. Отвечай кратко и на языке пользователя.'),
            ('placeholder', '{messages}')
        ])

        self.agent_chain = self.agent_prompt | self.llm_with_tools

        workflow = StateGraph(AgentState)

        workflow.add_node('agent_node', self._node_agent)
        workflow.add_node('tools_node', ToolNode(self.tools))

        workflow.set_entry_point('agent_node')

        workflow.add_conditional_edges(
            'agent_node',
            self._router,
            {
                'tools': 'tools_node',
                'end': END
            }
        )

        workflow.add_edge('tools_node', 'agent_node')

        self.app = workflow.compile()

    async def _node_agent(self, state: AgentState) -> dict:
        response = await self.agent_chain.ainvoke({'messages': state['messages']})

        return {'messages': [response]}

    def _router(self, state: AgentState) -> Literal['tools', 'end']:
        last_message = state['messages'][-1]
        if hasattr(last_message, 'tool_calls') and last_message.tool_calls:
            return 'tools'

        return 'end'

    async def ask(self, user_query: str) -> str:
        try:
            result = await self.app.ainvoke({'messages': [{'role': 'user', 'content': user_query}]})

            return result['messages'][-1].content
        except Exception as error:
            return f'Ошибка граффа: {error}'