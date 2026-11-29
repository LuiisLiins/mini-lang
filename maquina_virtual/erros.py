class ErroExecucao(Exception):
    def __init__(self, causa: str, origem: list[int] | None = None) -> None:
        self.causa = causa
        self.origem = origem
        super().__init__(str(self))

    def __str__(self) -> str:
        if self.origem:
            return f"{self.origem[0]}:{self.origem[1]}: erro de execução: {self.causa}"
        return f"erro de execução: {self.causa}"
