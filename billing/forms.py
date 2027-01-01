from django import forms

from shared.forms import BootstrapMixin

from .models import Brand, Customer, Invoice, Product, ProductGroup, Supplier


class BrandForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Brand
        fields = ["name", "description", "is_active"]


class GroupForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = ProductGroup
        fields = ["name", "is_active"]


class SupplierForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Supplier
        fields = ["name", "contact_name", "email", "phone", "address", "is_active"]


class ProductForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Product
        fields = [
            "name", "description", "brand", "group", "suppliers",
            "unit_price", "tax_rate", "stock", "is_active",
        ]


class CustomerForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Customer
        fields = [
            "dni", "first_name", "last_name", "email", "phone",
            "address", "is_active",
        ]


class InvoiceForm(BootstrapMixin, forms.ModelForm):
    class Meta:
        model = Invoice
        fields = ["customer"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["customer"].queryset = Customer.objects.filter(is_active=True)


class InvoiceLineForm(BootstrapMixin, forms.Form):
    """El precio NO se pide: sale del producto, así nadie lo altera."""

    product = forms.ModelChoiceField(
        label="Producto",
        queryset=Product.objects.filter(is_active=True).select_related("brand"),
    )
    quantity = forms.IntegerField(label="Cantidad", min_value=1)
    discount = forms.DecimalField(
        label="Descuento %",
        min_value=0,
        max_value=100,
        decimal_places=2,
        required=False,
    )


InvoiceLineFormSet = forms.formset_factory(
    InvoiceLineForm,
    extra=4,
    min_num=1,
    validate_min=True,
)


class ImportForm(BootstrapMixin, forms.Form):
    file = forms.FileField(label="Archivo CSV (máximo 1 MB)")

    def clean_file(self):
        file = self.cleaned_data["file"]
        if file.size > 1024 * 1024:
            raise forms.ValidationError("El archivo supera 1 MB.")
        return file
