import os
from abc import ABC, abstractmethod
from typing import Optional
from langchain_core.embeddings import Embeddings
from langchain_community.chat_models.tongyi import BaseChatModel
from langchain_community.chat_models.tongyi import ChatTongyi
from langchain_community.embeddings import DashScopeEmbeddings

from utils.config_handler import rag_conf

# 设置通义千问 API Key
os.environ['DASHSCOPE_API_KEY'] = 'sk-1ab99818c67749ac8d66761ab5438098'


from langchain_openai import ChatOpenAI

class BasemodelFactory(ABC):
    @abstractmethod
    def generator(self) -> Optional[Embeddings | BaseChatModel | ChatOpenAI]:
        pass

class CharModelFactory(BasemodelFactory):
    def generator(self) -> Optional[BaseChatModel]:
        return ChatTongyi(model=rag_conf['chat_model_name'])

class LocalChatModelFactory(BasemodelFactory):
    def generator(self) -> Optional[ChatOpenAI]:
        return ChatOpenAI(
            base_url=rag_conf.get('local_base_url', 'http://localhost:11434/v1'),
            api_key=rag_conf.get('local_api_key', 'ollama'),
            model=rag_conf.get('local_model_name', 'qwen2.5:7b'),
            temperature=0
        )

class EmbeddingsFactory(BasemodelFactory):
    def generator(self) -> Optional[Embeddings]:
        return DashScopeEmbeddings(model=rag_conf['embedding_model_name'])

# 根据配置选择模型，默认支持切换
if rag_conf.get('use_local_model', False):
    chat_model = LocalChatModelFactory().generator()
else:
    chat_model = CharModelFactory().generator()

embed_model = EmbeddingsFactory().generator()