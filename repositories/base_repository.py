from abc import ABC, abstractmethod


class BaseRepository(ABC):
    """Methods that every repository must have."""

    def __init__(self, conn):
        self.conn = conn

    @abstractmethod
    def get_all(self):
        pass

    @abstractmethod
    def get_by_id(self, id):
        pass

    @abstractmethod
    def add(self, data):
        pass

    @abstractmethod
    def update(self, id, data):
        pass

    @abstractmethod
    def delete(self, id):
        pass
