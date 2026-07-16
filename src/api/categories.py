from src.api import bp
from src.api.utils import (
    create_named_resource,
    delete_resource,
    get_one,
    paginated_collection,
    update_named_resource,
)
from src.models import Category


@bp.route('/categories', methods=['POST'])
def created_category():
    return create_named_resource(Category, 'api.get_category')


@bp.route('/categories', methods=['GET'])
def get_categories():
    return paginated_collection(Category, 'api.get_categories')


@bp.route('/categories/<int:id>', methods=['PUT'])
def update_category(id):
    return update_named_resource(Category, id, 'api.get_category')


@bp.route('/categories/<int:id>', methods=['GET'])
def get_category(id):
    return get_one(Category, id, status=201)


@bp.route('/categories/<int:id>', methods=['DELETE'])
def delete_category(id):
    return delete_resource(
        Category, id,
        "This category doesn't in database at id: " + str(id) + " !",
        "The category is deleting with successfull",
        status=201,
    )
