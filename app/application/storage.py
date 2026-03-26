from abc import ABC, abstractmethod
from typing import AsyncIterable


class BaseStorage(ABC):

    @abstractmethod
    async def save_chunks(
        self,
        file_id: str,
        file_stream: AsyncIterable[bytes],
        prefix: str,
        ext: str = "txt",
    ) -> str: ...

    @abstractmethod
    async def save(
        self,
        file_id: str,
        file_bytes: bytes,
        prefix: str,
        ext: str = "txt",
    ) -> str: ...

    @abstractmethod
    async def check(self) -> None: ...

    @abstractmethod
    async def read_lines(self, file_path: str) -> AsyncIterable[bytes]: ...
