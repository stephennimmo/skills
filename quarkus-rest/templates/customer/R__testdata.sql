INSERT INTO customer (customer_id, name, email) VALUES
    (1, 'Acme Corp', 'info@acme.example.com'),
    (2, 'Globex', 'contact@globex.example.com'),
    (3, 'To Be Deleted', 'delete@example.com')
ON CONFLICT (customer_id) DO NOTHING;
