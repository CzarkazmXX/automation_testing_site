"""
E-Commerce Demo Test Suite

Comprehensive Playwright test suite for testing e-commerce functionality
including product browsing, cart operations, checkout flow, and known bugs.

Test files:
- conftest.py: Pytest fixtures and configuration
- test_product_browsing.py: Product listing, detail, search tests
- test_cart_operations.py: Cart add, update, remove tests
- test_checkout_flow.py: Checkout and payment tests
- test_inventory_bugs.py: Inventory and stock tests
- test_race_conditions.py: Concurrency and race condition tests

Usage:
    pytest tests/ --headed
"""

__version__ = "1.0.0"
__author__ = "E-Commerce Demo Testing Team"
