"""Projeto de POO com Strategy para comparar preços de imóveis."""

import re
from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal
from statistics import median


def ler_positivo(mensagem: str) -> Decimal:
    """Aceita números como 6850, 6850.50 ou 6.850,50."""
    while True:
        entrada = input(mensagem).strip()
        if re.fullmatch(r"(?:[0-9]+|[0-9]{1,3}(?:\.[0-9]{3})+),[0-9]+", entrada):
            numero = entrada.replace(".", "").replace(",", ".")
        elif re.fullmatch(r"[0-9]{1,3}(?:\.[0-9]{3})+", entrada):
            numero = entrada.replace(".", "")
        elif re.fullmatch(r"[0-9]+(?:\.[0-9]+)?", entrada):
            numero = entrada
        else:
            print("Digite um número positivo, como 6850 ou 6.850,50.")
            continue
        valor = Decimal(numero)
        if valor > 0:
            return valor
        print("O valor deve ser maior que zero.")


def formatar(valor: Decimal) -> str:
    return f"{valor:,.2f}".translate(str.maketrans(",.", ".,"))


@dataclass(frozen=True)
class Imovel:
    area: Decimal
    preco_pedido_m2: Decimal

    @property
    def preco_total_pedido(self) -> Decimal:
        return self.area * self.preco_pedido_m2


class EstrategiaMercado(ABC):
    @abstractmethod
    def referencia_m2(self) -> Decimal:
        """Retorna o preço de referência por metro quadrado."""


@dataclass(frozen=True)
class ReferenciaInformada(EstrategiaMercado):
    valor_m2: Decimal

    def referencia_m2(self) -> Decimal:
        return self.valor_m2


@dataclass(frozen=True)
class MedianaComparaveis(EstrategiaMercado):
    valores_m2: tuple[Decimal, ...]

    def referencia_m2(self) -> Decimal:
        return median(self.valores_m2)


@dataclass(frozen=True)
class ResultadoAvaliacao:
    referencia_m2: Decimal
    valor_estimado: Decimal
    diferenca_m2: Decimal
    diferenca_total: Decimal
    diferenca_percentual: Decimal

    @property
    def situacao(self) -> str:
        if self.diferenca_m2 > 0:
            return "Acima da referência de mercado"
        if self.diferenca_m2 < 0:
            return "Abaixo da referência de mercado"
        return "Igual à referência de mercado"


@dataclass(frozen=True)
class AvaliadorImobiliario:
    estrategia: EstrategiaMercado

    def avaliar(self, imovel: Imovel) -> ResultadoAvaliacao:
        referencia = self.estrategia.referencia_m2()
        diferenca = imovel.preco_pedido_m2 - referencia
        return ResultadoAvaliacao(
            referencia_m2=referencia,
            valor_estimado=imovel.area * referencia,
            diferenca_m2=diferenca,
            diferenca_total=imovel.area * diferenca,
            diferenca_percentual=diferenca / referencia * 100,
        )


def main() -> None:
    print("Comparador de preços imobiliários")
    area = ler_positivo("Área do imóvel (m²): ")
    pedido = ler_positivo("Preço pedido pelo proprietário (R$/m²): ")
    imovel = Imovel(area, pedido)

    print("\n1. Usar uma referência de mercado informada")
    print("2. Calcular a mediana de três imóveis comparáveis")
    opcao = input("Escolha 1 ou 2: ").strip()
    while opcao not in {"1", "2"}:
        opcao = input("Opção inválida. Escolha 1 ou 2: ").strip()

    if opcao == "1":
        estrategia = ReferenciaInformada(ler_positivo("Referência de mercado (R$/m²): "))
    else:
        valores = tuple(
            ler_positivo(f"Preço do comparável {indice} (R$/m²): ")
            for indice in range(1, 4)
        )
        estrategia = MedianaComparaveis(valores)

    resultado = AvaliadorImobiliario(estrategia).avaliar(imovel)
    print(f"\nReferência: R$ {formatar(resultado.referencia_m2)}/m²")
    print(f"Preço total pedido: R$ {formatar(imovel.preco_total_pedido)}")
    print(f"Valor total estimado: R$ {formatar(resultado.valor_estimado)}")
    print(f"Diferença por m²: R$ {formatar(resultado.diferenca_m2)}")
    print(f"Diferença total: R$ {formatar(resultado.diferenca_total)}")
    print(f"Diferença percentual sobre a referência: {formatar(resultado.diferenca_percentual)}%")
    print(f"Situação: {resultado.situacao}")


if __name__ == "__main__":
    main()
