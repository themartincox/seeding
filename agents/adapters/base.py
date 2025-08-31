
from abc import ABC, abstractmethod

class ChatAdapter(ABC):
    domain: str

    @abstractmethod
    def locate_input(self, page): ...
    @abstractmethod
    def send(self, page, text: str): ...
    @abstractmethod
    def extract_reply(self, page) -> str: ...
    @abstractmethod
    def permalink(self, page) -> str: ...
