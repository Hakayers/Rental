
from typing import TypeVar, Generic


T = TypeVar("T")


class GenericRepository(Generic[T]):

    def __init__(self):
        self.__data: dict[str, T] = {}

    def add(self, item_id: str, item: T):
        if item_id in self.__data:
            raise ValueError("ID sudah terdaftar.")

        self.__data[item_id] = item

    def get(self, item_id: str) -> T | None:
        return self.__data.get(item_id)

    def get_all(self) -> list[T]:
        return list(self.__data.values())

    def remove(self, item_id: str) -> bool:
        if item_id not in self.__data:
            return False

        del self.__data[item_id]
        return True

    def count(self) -> int:
        return len(self.__data)
