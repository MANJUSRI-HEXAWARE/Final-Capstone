class MarketplaceError(Exception):
    """Base exception for the project."""


class RecordNotFoundError(MarketplaceError):
    pass


class ProposalAlreadyAcceptedError(MarketplaceError):   # BR1
    pass


class DuplicateProposalError(MarketplaceError):         # BR2
    pass


class ReviewNotAllowedError(MarketplaceError):          # BR3
    pass


class CommissionRuleError(MarketplaceError):            # BR4
    pass


class InvalidStatusError(MarketplaceError):
    pass


class InvalidInputError(MarketplaceError):
    pass


class DuplicateRecordError(MarketplaceError):
    pass