from app.core.exceptions.errors import ConflictError, NotFoundError 
from app.modules.catalog.models import Product 
from app.modules.catalog.repositories import ProductRepository 
from app.modules.catalog.schemas import ProductCreate, ProductRead, ProductUpdate , ProductFilters, Page

def to_read(product: Product) -> ProductRead: 
    return ProductRead.model_validate(product) # reads attributes, including the in_stock property 

class ProductService: 
    """Business rules. Knows nothing about HTTP."""

    def __init__(self, repo: ProductRepository) -> None: 
        self.repo = repo 

    async def get_product(self, slug: str) -> ProductRead:
        product = await self.repo.get_by_slug(slug) 
        if product is None: 
            raise NotFoundError("Product", slug) 
        return to_read(product) 
    
    async def create_product(self, data: ProductCreate) -> ProductRead: 
        if await self.repo.slug_exists(data.slug):
            raise ConflictError("Product", data.slug)
        product = await self.repo.add(Product(**data.model_dump())) 
        return to_read(product) 
    
    async def update_product(self, slug: str, data: ProductUpdate) -> ProductRead: 
        product = await self.repo.get_by_slug(slug) 
        if product is None: 
            raise NotFoundError("Product", slug) 
        for field, value in data.model_dump(exclude_unset=True).items(): 
            setattr(product, field, value) 
        return to_read(await self.repo.save(product)) 
    
    async def archive_product(self, slug: str) -> None: 
        product = await self.repo.get_by_slug(slug) 
        if product is None: 
            raise NotFoundError("Product", slug) 
        product.is_active = False 
        # archived, never deleted: old orders still point here

    async def list_products(self, filters: ProductFilters) -> Page: 
        if ( filters.min_price 
            and filters.max_price 
            and filters.min_price > filters.max_price 
        ): 
            filters.min_price, filters.max_price = (filters.max_price, filters.min_price) # swap them, user error
        items, total = await self.repo.search(filters) 

        pages = (
        (total + filters.page_size - 1) // filters.page_size
        if total > 0
        else 0
        )
        return Page( 
            items=[to_read(product) for product in items], 
            total=total, 
            page=filters.page, 
            page_size=filters.page_size, 
            pages=pages,
        )