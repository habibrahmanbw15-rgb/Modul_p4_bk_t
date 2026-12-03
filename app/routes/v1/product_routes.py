from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from marshmallow import ValidationError

from app.schemas.product_schema import (
    CategorySchema,
    ProductCreateSchema,
    ProductUpdateSchema,
)
from app.services.product_service import ProductService
from app.utils.response_helper import fail_response, success_response

from .auth_jwt_routes import role_required

create_product_schema = ProductCreateSchema()
update_product_schema = ProductUpdateSchema()
category_schema = CategorySchema()
product_bp = Blueprint("product_bp", __name__)


@product_bp.route("/categories", methods=["GET"])
@jwt_required()
def get_categories():
    categories = ProductService.get_categories()
    return success_response(
        data={"categories": categories, "total": len(categories)},
        message="List kategori berhasil diambil",
        code=200,
    )

@product_bp.route("/categories/<int:categories_id>", methods=["GET"])
@jwt_required()
def get_categories_by_id(categories_id):
    categories = ProductService.get_categories_id(categories_id)
    if not categories:
        return fail_response(
            {"categories_id": f"categori dengan ID {categories_id} tidak ada"},404
        )
    return success_response(
        data=categories,message="detail categori ditemukan",code=200
    )

@product_bp.route("/items", methods=["POST"])
@jwt_required()
@role_required("admin")
def create_item():
    if not request.is_json:
        return fail_response({"content_type": "Header harus application/json"}, 400)

    data = request.get_json()
    if not data:
        return fail_response({"body": "Body request tidak boleh kosong"}, 400)

    try:
        validated_data = create_product_schema.load(data)
    except ValidationError as err:
        return fail_response(err.messages, 400)

    try:
        new_item = ProductService.create_item_data(validated_data)
    except ValueError as e:
        return fail_response(
            {
                "price": "Format price tidak valid (harus angka)",
                "category_id": "Format category_id atau data tidak valid",
                "detail": str(e),
            },
            400,
        )

    return success_response(
        data=new_item, message="Data barang berhasil ditambahkan", code=201
    )

@product_bp.route("/items", methods=["GET"])
@jwt_required()
def get_items():
    category_query = request.args.get("category")
    min_price_query = request.args.get("min_price")

    try:
        filtered = ProductService.get_filtered_items(
            category_query, min_price_query
        )
    except ValueError:
        # Menggunakan fail_response dengan menyertakan nama field yang error
        return fail_response(
            {
                "category": "Query parameter harus integer",
                "min_price": "Query parameter harus angka valid",
            },
            400,
        )

    return success_response(
        data={"items": filtered, "total": len(filtered)},
        message="List barang berhasil diambil",
        code=200,
    )


@product_bp.route("/items/<int:item_id>", methods=["GET"])
@jwt_required()
def get_item_by_id(item_id):
    item = ProductService.get_item_detail(item_id)
    if not item:
        return fail_response(
            {"item_id": f"Barang dengan ID {item_id} tidak ditemukan"}, 404
        )
    return success_response(
        data=item, message="Detail barang ditemukan", code=200
    )


@product_bp.route("/items/<int:item_id>", methods=["PUT"])
@jwt_required()
@role_required("admin")
def update_item(item_id):
    if not request.is_json:
        return fail_response({"content_type": "Header harus application/json"}, 400)

    data = request.get_json(silent=True)
    if not data:
        return fail_response({"body": "Body request tidak boleh kosong"}, 400)

    try:
        validated_data = update_product_schema.load(data, partial=True)
    except ValidationError as err:
        return fail_response(err.messages, 400)

    try:
        updated_item = ProductService.update_item_data(item_id, validated_data)
        if not updated_item:
            return fail_response(
                {"item_id": f"Barang dengan ID {item_id} tidak ditemukan"}, 404
            )
    except ValueError as e:
        return fail_response({"detail": str(e)}, 400)

    return success_response(
        data=updated_item, message="Data barang berhasil diperbarui", code=200
    )


@product_bp.route("/items/<int:item_id>", methods=["DELETE"])
@jwt_required()
@role_required("admin")
def delete_item(item_id):
    
    success = ProductService.remove_item(item_id)
    if not success:
        return fail_response(
            {"item_id": f"Barang dengan ID {item_id} tidak ditemukan"}, 404
        )

    return success_response(message="Data barang berhasil dihapus", code=200)

@product_bp.route("/categories", methods=["POST"])
@jwt_required()
@role_required("admin")
def create_category():
    if not request.is_json:
        return fail_response({"content_type": "Header harus application/json"}, 400)

    data = request.get_json(silent=True)
    if not data:
        return fail_response({"body": "Body request tidak boleh kosong"}, 400)

    try:
        validated_data = category_schema.load(data)
    except ValidationError as err:
        return fail_response(err.messages, 400)

    try:
        new_category = ProductService.create_category_data(validated_data)
    except ValueError as e:
        return fail_response({"name": str(e)}, 400)

    return success_response(
        data=new_category, message="Kategori berhasil ditambahkan", code=201
    )


@product_bp.route("/categories/<int:categories_id>", methods=["PUT"])
@jwt_required()
@role_required("admin")
def update_category(categories_id):
    if not request.is_json:
        return fail_response({"content_type": "Header harus application/json"}, 400)

    data = request.get_json(silent=True)
    if not data:
        return fail_response({"body": "Body request tidak boleh kosong"}, 400)

    try:
        validated_data = category_schema.load(data, partial=True)
    except ValidationError as err:
        return fail_response(err.messages, 400)

    updated_category = ProductService.update_category_data(categories_id, validated_data)
    if not updated_category:
        return fail_response(
            {"categories_id": f"Kategori dengan ID {categories_id} tidak ditemukan"},
            404,
        )

    return success_response(
        data=updated_category, message="Kategori berhasil diperbarui", code=200
    )

#delete category
@product_bp.route("/categories/<int:categories_id>", methods=["DELETE"])
@jwt_required()
@role_required("admin")
def delete_category(categories_id):
    status = ProductService.remove_category(categories_id)
    if status == "not_found":
        return fail_response(
            {"categories_id": f"Kategori dengan ID {categories_id} tidak ditemukan"},
            404,
        )
    if status == "in_use":
        return fail_response(
            {"categories_id": "Kategori tidak dapat dihapus karena masih memiliki produk"},
            400,
        )

    return success_response(message="Data kategori berhasil dihapus", code=200)