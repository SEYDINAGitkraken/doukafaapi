from src.api import bp
from src.api.utils import (
    create_named_resource,
    delete_resource,
    get_one,
    paginated_collection,
    update_named_resource,
)
from src.models import Plat


@bp.route('/plats', methods=['POST'])
def created_plat():
    return create_named_resource(Plat, 'api.get_plat')


@bp.route('/plats', methods=['GET'])
def get_plats():
    return paginated_collection(Plat, 'api.get_plats')


@bp.route('/plats/<int:id>', methods=['PUT'])
def update_plat(id):
    return update_named_resource(Plat, id, 'api.get_plat')


@bp.route('/plats/<int:id>', methods=['GET'])
def get_plat(id):
    return get_one(Plat, id, status=201)


@bp.route('/plats/<int:id>', methods=['DELETE'])
def delete_plat(id):
    return delete_resource(
        Plat, id,
        "This plat doesn't in database at id: " + str(id) + " !",
        "The plat is deleting with successfull",
        status=201,
    )
