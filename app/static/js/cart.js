// Cart operations with intentional bugs for testing

document.addEventListener('DOMContentLoaded', function() {
    
    // Add to cart functionality - BUG #3: Race condition on rapid clicks
    document.querySelectorAll('.add-to-cart-btn').forEach(button => {
        button.addEventListener('click', function() {
            const productId = this.getAttribute('data-product-id');
            const quantity = document.getElementById('quantity')?.value || 1;
            
            // No button disabling here - allows rapid clicks (BUG #3)
            
            fetch('/api/cart/add', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    product_id: productId,
                    quantity: parseInt(quantity)
                })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    alert('Added to cart!');
                    // Could reload or update cart count here
                } else {
                    alert('Error: ' + (data.error || 'Unknown error'));
                }
            })
            .catch(error => {
                alert('Error adding to cart: ' + error);
            });
        });
    });
    
    // Update quantity - BUG #4: No validation for negative quantities
    document.querySelectorAll('.quantity-input').forEach(input => {
        input.addEventListener('change', function() {
            const itemId = this.getAttribute('data-item-id');
            const quantity = parseInt(this.value);
            
            // BUG #4: No check for quantity < 1
            
            fetch('/api/cart/update', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    item_id: itemId,
                    quantity: quantity
                })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    updateCartTotals();
                } else {
                    alert('Error updating cart');
                }
            });
        });
    });
    
    // Remove item from cart
    document.querySelectorAll('.remove-item-btn').forEach(button => {
        button.addEventListener('click', function() {
            const itemId = this.getAttribute('data-item-id');
            
            if (confirm('Remove this item from cart?')) {
                fetch(`/api/cart/remove/${itemId}`, {
                    method: 'POST'
                })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        // Remove the row
                        document.querySelector(`tr[data-item-id="${itemId}"]`).remove();
                        updateCartTotals();
                        
                        // Check if cart is empty
                        if (document.querySelectorAll('tbody tr').length === 0) {
                            location.reload();
                        }
                    } else {
                        alert('Error removing item');
                    }
                });
            }
        });
    });
    
    // Update cart totals - BUG #5: Calculation mismatch with backend
    function updateCartTotals() {
        let subtotal = 0;
        
        document.querySelectorAll('tbody tr').forEach(row => {
            const price = parseFloat(row.querySelector('td:nth-child(2)').textContent.replace('$', ''));
            const quantity = parseInt(row.querySelector('.quantity-input').value);
            const itemTotal = price * quantity;
            
            // BUG #5: JavaScript calculation might differ from backend
            // Especially with large quantities (floating point precision)
            
            row.querySelector('.item-total').textContent = '$' + itemTotal.toFixed(2);
            subtotal += itemTotal;
        });
        
        document.getElementById('cart-subtotal').textContent = '$' + subtotal.toFixed(2);
        document.getElementById('cart-total').textContent = '$' + subtotal.toFixed(2);
    }
});
