# Blue Sale API

API REST (JSON-RPC) para la **creación de órdenes de venta** en Odoo desde sistemas externos, autenticada mediante API Keys.

---

## Instalación

1. Instalar primero el módulo `blue_sale_extension` (dependencia directa).
2. Copiar el módulo en la ruta de addons:
   ```bash
   cp -r blue_sale_api /opt/Odoo/extra_addons/
   ```
3. Reiniciar Odoo y actualizar la lista de aplicaciones.
4. Instalar `Blue Sale Api` desde **Aplicaciones**.
5. Crear una API Key para el usuario que consumirá el endpoint:
   - Ir a **Ajustes → Usuarios → (usuario) → pestaña API Keys**.
   - Crear una clave con scope `rpc`.

### Dependencias

| Módulo                | Tipo      |
|-----------------------|-----------|
| `base`                | Requerido |
| `sale`                | Requerido |
| `blue_sale_extension` | Requerido |

---

## Arquitectura

```
blue_sale_api/
├── controllers/
│   ├── __init__.py
│   └── controllers.py     # Endpoint + lógica de validación y creación
├── __manifest__.py
└── __init__.py
```

### Endpoint

| Método | Ruta                   | Auth   | Tipo     |
|--------|------------------------|--------|----------|
| `POST` | `/api/v1/sale-order`   | `none` | JSON-RPC |

### Flujo de la petición

```
Request → Validar Bearer Token (API Key)
        → Actualizar entorno con usuario autenticado
        → Validar campos requeridos (partner_id, order_lines)
        → Validar existencia del partner
        → Validar existencia de cada producto
        → Crear sale.order con status "pending"
        → Retornar {order_id, status, name}
```

### Payload de ejemplo

```json
{
    "partner_id": 3,
    "order_lines": [
        {
            "product_id": 1,
            "quantity": 2,
            "price_unit": 100.00
        },
        {
            "product_id": 2,
            "quantity": 1,
            "price_unit": 500.00
        }
    ],
    "note": "Order created via API"
}
```

**Header requerido:**
```
Authorization: Bearer <API_KEY>
```

---

## Decisiones Técnicas

| Decisión | Justificación |
|----------|---------------|
| **`auth='none'` + validación manual de API Key** | Se omite la autenticación estándar de Odoo para permitir acceso desde sistemas externos sin sesión. La autenticación se resuelve manualmente con `res.users.apikeys._check_credentials()` y luego se inyecta el usuario al entorno con `request.update_env(user=user_id)`. |
| **JSON-RPC en vez de `type='http'`** | Se usa `type='jsonrpc'` para mantener consistencia con el protocolo estándar de comunicación de Odoo, facilitando la integración con clientes que ya usan JSON-RPC. |
| **`csrf=False`** | Necesario para endpoints consumidos por clientes externos (no navegador) que no manejan tokens CSRF. |
| **Validación en capas separadas** | El flujo separa: validación de partner (`_validate_partner`), validación de productos (`_validate_products`) y creación (`_create_sale_order`). Permite reutilización y facilita testing unitario. |
| **`authorization_status = 'pending'`** | Las órdenes creadas vía API nacen en estado "pending" (no "draft") para forzar el flujo de aprobación definido en `blue_sale_extension` antes de confirmar. |
| **Uso de `.sudo()` para browse/search/create** | El usuario de API puede tener permisos limitados; `.sudo()` garantiza que la operación se ejecute sin restricciones de ACL, delegando el control de acceso al token. |
| **Dependencia explícita de `blue_sale_extension`** | El API crea órdenes con campos de ese módulo (`authorization_status`), por lo que la dependencia se declara en el manifest para garantizar el orden de instalación. |
