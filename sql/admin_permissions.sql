grant insert, update, delete
on public.products
to authenticated;

create policy "Admin can manage products"
on public.products
for all
to authenticated
using (
    auth.uid() = '9364f9d3-1373-48d5-b879-df11935b6345'::uuid
)
with check (
    auth.uid() = '9364f9d3-1373-48d5-b879-df11935b6345'::uuid
);