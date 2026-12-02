"""Exceções de domínio."""
class DomainError(Exception):
    """Classe base de todo erro previsto de negócio."""
    message = "Não foi possível concluir a operação."

    def __init__(self, message: str | None = None) -> None:
        self.message = message or type(self).message
        super().__init__(self.message)

#-----------------------------------------------------------------
# Recurso inexistente — a camada HTTP traduz esta família em 404
#-----------------------------------------------------------------
class ResourceNotFound(DomainError):
    """Pediram um registro que não existe."""
    message = "Recurso não encontrado."

class UserNotFound(ResourceNotFound):
    message = "Usuário não encontrado."

class TaskNotFound(ResourceNotFound):
    message = "Tarefa não encontrada."

#-----------------------------------------------------------------
# Regra de negócio violada — a camada HTTP traduz esta família em 422
#-----------------------------------------------------------------
class BusinessRuleViolated(DomainError):
    """A operação é compreensível, mas contraria uma regra do negócio."""
    message = "Operação recusada por uma regra de negócio."

class ObrigatoryTitle(BusinessRuleViolated):
    message = "O título da tarefa não pode ficar vazio."

class InvalidValue(BusinessRuleViolated):
    """Valor fora do conjunto aceito por um campo do domínio."""
    message = "Valor inválido para o campo."

#-----------------------------------------------------------------
# Conflito e autenticação — traduzidos em 409, 401 e 403
#-----------------------------------------------------------------
class EmailAlreadyRegistered(DomainError):
    """RN-01: um e-mail não pode ser usado por dois usuários.

    A mensagem é a mesma que o front-end já exibe hoje no cadastro.
    """
    message = "Já existe uma conta com este e-mail."

class NotAuthenticated(DomainError):
    """Família dos erros de identidade — a camada HTTP traduz em 401."""
    message = "É preciso entrar na conta para continuar."

class InvalidCredentials(NotAuthenticated):
    """E-mail inexistente ou senha incorreta."""
    message = "E-mail ou senha incorretos."

class InvalidToken(NotAuthenticated):
    """Token de acesso ausente, expirado, adulterado ou de usuário removido."""
    message = "Sessão inválida. Entre novamente."

class AcessNotAuthorized(DomainError):
    """Tentativa de mexer em uma tarefa que pertence a outro usuário."""
    message = "Esta tarefa pertence a outro usuário."
    
# --------------------------------------------------------------------------
# Recuperação de senha e serviços externos
# --------------------------------------------------------------------------

class InvalidPasswordResetToken(BusinessRuleViolated):
    """Invalid, expired, or already used password reset link (422).

    The message is the same in all three cases: the user only needs to know
    that they must request a new link.
    """

    message = "Invalid or expired link. Request a new password reset email."


class EmailSendingFailed(DomainError):
    """The email service rejected the request or did not respond (503)."""

    message = (
        "The email could not be sent right now. "
        "Please try again in a few minutes."
    )