"""Envio de e-mail: o contrato e as implementações.
Mesma ideia do `HashDeSenha`: o resto da aplicação depende do contrato
`EnviadorDeEmail`. Quem envia de verdade é o Resend; sem chave configurada, o
e-mail aparece no terminal.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

import httpx

from app.core.exceptions import FalhaNoEnvioDeEmail


class EmailSender(ABC):
    """Contrato de quem sabe enviar um e-mail."""

    @abstractmethod
    def send(self, recipient: str, subject: str, html: str) -> None:
        """Envia o e-mail ou levanta `FalhaNoEnvioDeEmail`."""


class ResendEmailSender(EmailSender):
    """Envia pela API do Resend: um POST com JSON e a chave no cabeçalho."""

    URL = "https://api.resend.com/emails"

    def __init__(
        self,
        api_key: str,
        sender: str,
        transport: httpx.BaseTransport | None = None,
    ) -> None:
        self._api_key = api_key
        self._sender = sender

        # Opcional: outra conexão HTTP. No uso normal fica vazio (None).
        self._transport = transport

    def send(
        self,
        recipient: str,
        subject: str,
        html: str,
    ) -> None:
        body = {
            "from": self._sender,
            "to": [recipient],
            "subject": subject,
            "html": html,
        }

        try:
            with httpx.Client(
                timeout=10,
                transport=self._transport,
            ) as client:
                response = client.post(
                    self.URL,
                    headers={
                        "Authorization": f"Bearer {self._api_key}"
                    },
                    json=body,
                )

        except httpx.HTTPError as error:
            # Sem resposta: sem internet, Resend fora do ar ou demorou mais de 10 s.
            raise FalhaNoEnvioDeEmail() from error

        if response.is_error:
            # O motivo vai para o terminal da API (ajuda a corrigir a configuração);
            # para quem está na tela, só a mensagem genérica.
            print(f"[Resend] {response.status_code}: {response.text}")
            raise FalhaNoEnvioDeEmail()


class ConsoleEmailSender(EmailSender):
    """Para desenvolver sem chave do Resend: mostra o e-mail no terminal da API."""

    def send(
        self,
        recipient: str,
        subject: str,
        html: str,
    ) -> None:
        print(
            f"\n[E-mail NÃO enviado: RESEND_API_KEY vazia]"
            f"\nPara: {recipient}"
            f"\nAssunto: {subject}"
            f"\n{html}\n"
        )