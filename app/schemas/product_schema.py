from marshmallow import Schema, ValidationError, fields, validate, validates


class ProductCreateSchema(Schema):
    name = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=120, error="Nama produk harus 2–120 karakter"),
        error_messages={"required": "Field name wajib diisi"},
    )
    price = fields.Float(
        required=True,
        error_messages={
            "required": "Field price wajib diisi",
            "invalid": "Format price tidak valid (harus angka)",
        },
    )
    category_id = fields.Int(
        required=True,
        validate=validate.Range(min=1, error="category_id harus berupa angka bulat positif"),
        error_messages={
            "required": "Field category_id wajib diisi",
            "invalid": "Format category_id tidak valid (harus angka bulat)",
        },
    )
    stock = fields.Int(
        load_default=0,
        error_messages={"invalid": "Format stock tidak valid (harus angka bulat)"},
    )

    @validates("price")
    def validate_price(self, value, **kwargs):
        if value <= 0:
            raise ValidationError("Harga produk harus lebih besar dari 0")

    @validates("stock")
    def validate_stock(self, value, **kwargs):
        if value < 0:
            raise ValidationError("Stok produk tidak boleh kurang dari 0")


class ProductUpdateSchema(Schema):
    name = fields.Str(
        validate=validate.Length(min=2, max=120, error="Nama produk harus 2–120 karakter")
    )
    price = fields.Float(
        error_messages={"invalid": "Format price tidak valid (harus angka)"}
    )
    category_id = fields.Int(
        validate=validate.Range(min=1, error="category_id harus berupa angka bulat positif"),
        error_messages={"invalid": "Format category_id tidak valid (harus angka bulat)"},
    )
    stock = fields.Int(
        error_messages={"invalid": "Format stock tidak valid (harus angka bulat)"}
    )

    @validates("price")
    def validate_price(self, value, **kwargs):
        if value is not None and value <= 0:
            raise ValidationError("Harga produk harus lebih besar dari 0")

    @validates("stock")
    def validate_stock(self, value, **kwargs):
        if value is not None and value < 0:
            raise ValidationError("Stok produk tidak boleh kurang dari 0")

class CategorySchema(Schema):
    name = fields.Str(
        required=True,
        validate=validate.Length(min=2, max=100, error="Nama kategori harus 2–100 karakter"),
        error_messages={"required": "Field name wajib diisi"},
    )

    @validates("name")
    def validate_name(self, value, **kwargs):
        if not value.strip():
            raise ValidationError("Nama kategori tidak boleh kosong atau hanya spasi")