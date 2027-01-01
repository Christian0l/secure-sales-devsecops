class RecentStack:
    """Pila (LIFO) de tamaño limitado y sin repetidos."""

    def __init__(self, items=None, limit=5):
        self.__items = list(items or [])
        self.__limit = limit

    def push(self, item):
        if item in self.__items:
            self.__items.remove(item)
        self.__items.append(item)
        if len(self.__items) > self.__limit:
            self.__items.pop(0)  # sale el más antiguo, el fondo de la pila

    @property
    def items(self):
        """Copia en el orden guardado (la cima es el último)."""
        return self.__items.copy()

    @property
    def from_top(self):
        return self.__items[::-1]
