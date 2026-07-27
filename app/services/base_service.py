from app.services.result import ResultHelper


class BaseService(ResultHelper):
    """Lean base wiring the ResultHelper mixin — mirrors mrsrv2's app/Services/V2/BaseService.php.

    Single level only: this app has one feature/service, so there is no
    project-wide CRUD scaffolding to DRY up (unlike mrsrv2's multi-tier
    RestServiceEloquent -> MasterDataServiceEloquent -> ... chain).
    """
