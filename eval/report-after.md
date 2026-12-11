# NL2SQL 评测报告 - after

执行准确率（结果集一致判定）: **25/25 = 100.0%**

- simple: 8/8 = 100.0%
- medium: 9/9 = 100.0%
- complex: 8/8 = 100.0%

## 逐题结果

### Q1 [simple] PASS - 一共有多少个注册用户？
- 标准SQL: `SELECT COUNT(*) FROM users`
- Agent SQL: `SELECT COUNT(*) AS total_users FROM users`
- 期望结果: [[5]]
- 实际结果: [['5']]

### Q2 [simple] PASS - 每个订单状态各有多少单？
- 标准SQL: `SELECT status, COUNT(*) FROM orders GROUP BY status`
- Agent SQL: `SELECT status, COUNT(*) AS order_count FROM orders GROUP BY status`
- 期望结果: [['cancelled', 1], ['completed', 6], ['pending', 3]]
- 实际结果: [['cancelled', '1'], ['completed', '6'], ['pending', '3']]

### Q3 [simple] PASS - 价格最高的商品叫什么、多少钱？
- 标准SQL: `SELECT name, price FROM products ORDER BY price DESC LIMIT 1`
- Agent SQL: `SELECT name, price FROM products ORDER BY price DESC LIMIT 1`
- 期望结果: [['笔记本电脑', 4999.0]]
- 实际结果: [['笔记本电脑', '4999.00']]

### Q4 [simple] PASS - 库存低于10的商品有哪些？
- 标准SQL: `SELECT name, stock FROM products WHERE stock < 10`
- Agent SQL: `SELECT id, name, stock, price FROM products WHERE stock < 10`
- 期望结果: []
- 实际结果: []

### Q5 [simple] PASS - 已完成订单的总金额是多少？
- 标准SQL: `SELECT SUM(total_amount) FROM orders WHERE status='completed'`
- Agent SQL: `SELECT SUM(total_amount) AS completed_amount FROM orders WHERE status = 'completed'`
- 期望结果: [[11142.0]]
- 实际结果: [['11142.00']]

### Q6 [simple] PASS - 一共有多少个商品分类？
- 标准SQL: `SELECT COUNT(*) FROM categories`
- Agent SQL: `SELECT COUNT(*) AS category_count FROM categories`
- 期望结果: [[5]]
- 实际结果: [['5']]

### Q7 [simple] PASS - 平均每单金额是多少？
- 标准SQL: `SELECT AVG(total_amount) FROM orders`
- Agent SQL: `SELECT SUM(total_amount) / COUNT(id) AS avg_order_amount FROM orders`
- 期望结果: [[1179.9]]
- 实际结果: [['1179.9000000000000000000000000000000000000000']]

### Q8 [simple] PASS - 最近一笔订单是什么时间下的？
- 标准SQL: `SELECT MAX(order_date) FROM orders`
- Agent SQL: `SELECT MAX(order_date) AS latest_order_time FROM orders`
- 期望结果: [['2025-06-07 18:00:00']]
- 实际结果: [['2025-06-07 18:00:00']]

### Q9 [medium] PASS - 每个用户下了多少单？包括没下过单的用户
- 标准SQL: `SELECT u.username, COUNT(o.id) FROM users u LEFT JOIN orders o ON o.user_id=u.id GROUP BY u.id, u.username`
- Agent SQL: `SELECT u.username, COUNT(o.id) AS order_count FROM users u LEFT JOIN orders o ON o.user_id = u.id GROUP BY u.id, u.username`
- 期望结果: [['alice', 2], ['bob', 2], ['cathy', 2], ['daniel', 2], ['emily', 2]]
- 实际结果: [['alice', '2'], ['bob', '2'], ['cathy', '2'], ['daniel', '2'], ['emily', '2']]

### Q10 [medium] PASS - 消费金额最高的5个用户是谁？
- 标准SQL: `SELECT u.username, SUM(o.total_amount) AS amt FROM users u JOIN orders o ON o.user_id=u.id GROUP BY u.id, u.username ORDER BY amt DESC LIMIT 5`
- Agent SQL: `SELECT u.username, SUM(o.total_amount) AS total_spent FROM users u JOIN orders o ON o.user_id = u.id GROUP BY u.id, u.username ORDER BY total_spent DESC LIMIT 5`
- 期望结果: [['emily', 5242.0], ['alice', 3902.0], ['cathy', 1728.0], ['daniel', 464.0], ['bob', 463.0]]
- 实际结果: [['emily', '5242.00'], ['alice', '3902.00'], ['cathy', '1728.00'], ['daniel', '464.00'], ['bob', '463.00']]

### Q11 [medium] PASS - 购买数量最高的商品是什么？
- 标准SQL: `SELECT p.name, SUM(oi.quantity) AS qty FROM products p JOIN order_items oi ON oi.product_id=p.id GROUP BY p.id, p.name ORDER BY qty DESC LIMIT 1`
- Agent SQL: `SELECT p.name, SUM(oi.quantity) AS total_quantity FROM products p JOIN order_items oi ON oi.product_id = p.id GROUP BY p.id, p.name ORDER BY total_quantity DESC LIMIT 1`
- 期望结果: [['牛奶', 9]]
- 实际结果: [['牛奶', '9']]

### Q12 [medium] PASS - 每个分类下有多少个商品？
- 标准SQL: `SELECT c.name, COUNT(pc.product_id) FROM categories c LEFT JOIN product_categories pc ON pc.category_id=c.id GROUP BY c.id, c.name`
- Agent SQL: `SELECT c.name, COUNT(pc.product_id) AS product_count FROM categories c LEFT JOIN product_categories pc ON pc.category_id = c.id GROUP BY c.id, c.name`
- 期望结果: [['电子产品', 3], ['服装', 2], ['图书', 2], ['家居用品', 2], ['食品', 2]]
- 实际结果: [['电子产品', '3'], ['服装', '2'], ['图书', '2'], ['家居用品', '2'], ['食品', '2']]

### Q13 [medium] PASS - 哪个商品出现在订单明细里的次数最多？
- 标准SQL: `SELECT p.name, COUNT(*) AS cnt FROM products p JOIN order_items oi ON oi.product_id=p.id GROUP BY p.id, p.name ORDER BY cnt DESC LIMIT 1`
- Agent SQL: `SELECT p.name, COUNT(*) AS appear_count FROM order_items oi JOIN products p ON p.id = oi.product_id GROUP BY p.id, p.name ORDER BY appear_count DESC LIMIT 1`
- 期望结果: [['牛奶', 4]]
- 实际结果: [['牛奶', '4']]

### Q14 [medium] PASS - 已取消订单涉及多少个不同用户？
- 标准SQL: `SELECT COUNT(DISTINCT user_id) FROM orders WHERE status='cancelled'`
- Agent SQL: `SELECT COUNT(DISTINCT user_id) AS cancelled_user_count FROM orders WHERE status = 'cancelled'`
- 期望结果: [[1]]
- 实际结果: [['1']]

### Q15 [medium] PASS - 每个月的订单数和总金额是多少？
- 标准SQL: `SELECT FORMATDATETIME(order_date,'yyyy-MM') AS m, COUNT(*), SUM(total_amount) FROM orders GROUP BY m ORDER BY m`
- Agent SQL: `SELECT FORMATDATETIME(order_date, 'yyyy-MM') AS "month", COUNT(id) AS order_count, SUM(total_amount) AS total_amount FROM orders GROUP BY FORMATDATETIME(order_date, 'yyyy-MM') ORDER BY "month"`
- 期望结果: [['2025-06', 10, 11799.0]]
- 实际结果: [['2025-06', '10', '11799.00']]

### Q16 [medium] PASS - 客单价最高的用户是谁？
- 标准SQL: `SELECT u.username, SUM(o.total_amount)/COUNT(o.id) AS aov FROM users u JOIN orders o ON o.user_id=u.id GROUP BY u.id, u.username ORDER BY aov DESC LIMIT 1`
- Agent SQL: `SELECT u.username, SUM(o.total_amount) / COUNT(o.id) AS avg_order_amount FROM orders o JOIN users u ON o.user_id = u.id GROUP BY u.id, u.username ORDER BY avg_order_amount DESC LIMIT 1`
- 期望结果: [['emily', 2621.0]]
- 实际结果: [['emily', '2621.0000000000000000000000000000000000000000']]

### Q17 [medium] PASS - 从没被购买过的商品有哪些？
- 标准SQL: `SELECT p.name FROM products p LEFT JOIN order_items oi ON oi.product_id=p.id WHERE oi.id IS NULL`
- Agent SQL: `SELECT p.id, p.name FROM products p WHERE NOT EXISTS (SELECT 1 FROM order_items oi WHERE oi.product_id = p.id)`
- 期望结果: [['沙发']]
- 实际结果: [['7', '沙发']]

### Q18 [complex] PASS - 销售额最高的商品分类是什么？
- 标准SQL: `SELECT c.name, SUM(oi.quantity*oi.unit_price) AS amt FROM categories c JOIN product_categories pc ON pc.category_id=c.id JOIN order_items oi ON oi.product_id=pc.product_id GROUP BY c.id, c.name ORDER BY amt DESC LIMIT 1`
- Agent SQL: `SELECT c.name, SUM(oi.quantity * oi.unit_price) AS sales FROM categories c JOIN product_categories pc ON pc.category_id = c.id JOIN order_items oi ON oi.product_id = pc.product_id GROUP BY c.id, c.name ORDER BY sales DESC LIMIT 1`
- 期望结果: [['电子产品', 9196.0]]
- 实际结果: [['电子产品', '9196.00']]

### Q19 [complex] PASS - GMV是多少？
- 标准SQL: `SELECT SUM(total_amount) FROM orders WHERE status IN ('completed','pending')`
- Agent SQL: `SELECT SUM(total_amount) AS gmv FROM orders WHERE status IN ('completed','pending')`
- 期望结果: [[11734.0]]
- 实际结果: [['11734.00']]

### Q20 [complex] PASS - 复购用户有多少个？
- 标准SQL: `SELECT COUNT(*) FROM (SELECT user_id FROM orders GROUP BY user_id HAVING COUNT(*)>=2) t`
- Agent SQL: `SELECT COUNT(*) AS repurchase_user_count FROM (SELECT user_id FROM orders GROUP BY user_id HAVING COUNT(*) >= 2) t`
- 期望结果: [[5]]
- 实际结果: [['5']]

### Q21 [complex] PASS - 每个分类的平均商品价格是多少？
- 标准SQL: `SELECT c.name, AVG(p.price) FROM categories c JOIN product_categories pc ON pc.category_id=c.id JOIN products p ON p.id=pc.product_id GROUP BY c.id, c.name`
- Agent SQL: `SELECT c.name, AVG(p.price) AS avg_price FROM categories c JOIN product_categories pc ON pc.category_id = c.id JOIN products p ON p.id = pc.product_id GROUP BY c.id, c.name`
- 期望结果: [['电子产品', 2865.6666666666665], ['服装', 244.0], ['图书', 54.0], ['家居用品', 1599.0], ['食品', 20.0]]
- 实际结果: [['电子产品', '2865.666666666667'], ['服装', '244.000000000000'], ['图书', '54.000000000000'], ['家居用品', '1599.000000000000'], ['食品', '20.000000000000']]

### Q22 [complex] PASS - 购买过电子产品分类商品的用户有多少？
- 标准SQL: `SELECT COUNT(DISTINCT o.user_id) FROM orders o JOIN order_items oi ON oi.order_id=o.id JOIN product_categories pc ON pc.product_id=oi.product_id JOIN categories c ON c.id=pc.category_id WHERE c.name='电子产品'`
- Agent SQL: `SELECT COUNT(DISTINCT o.user_id) AS user_count FROM orders o JOIN order_items oi ON oi.order_id = o.id JOIN product_categories pc ON pc.product_id = oi.product_id JOIN categories c ON c.id = pc.category_id WHERE c.name = '电子产品'`
- 期望结果: [[3]]
- 实际结果: [['3']]

### Q23 [complex] PASS - 订单金额高于平均订单金额的订单有多少单？
- 标准SQL: `SELECT COUNT(*) FROM orders WHERE total_amount > (SELECT AVG(total_amount) FROM orders)`
- Agent SQL: `SELECT COUNT(*) AS order_count FROM orders WHERE total_amount > (SELECT AVG(total_amount) FROM orders)`
- 期望结果: [[3]]
- 实际结果: [['3']]

### Q24 [complex] PASS - 每个用户最近一次下单时间是什么时候？
- 标准SQL: `SELECT u.username, MAX(o.order_date) FROM users u LEFT JOIN orders o ON o.user_id=u.id GROUP BY u.id, u.username`
- Agent SQL: `SELECT u.id, u.username, MAX(o.order_date) AS last_order_time FROM users u LEFT JOIN orders o ON o.user_id = u.id GROUP BY u.id, u.username`
- 期望结果: [['alice', '2025-06-05 21:03:00'], ['bob', '2025-06-06 08:10:00'], ['cathy', '2025-06-06 14:48:00'], ['daniel', '2025-06-07 10:15:00'], ['emily', '2025-06-07 18:00:00']]
- 实际结果: [['1', 'alice', '2025-06-05 21:03:00'], ['2', 'bob', '2025-06-06 08:10:00'], ['3', 'cathy', '2025-06-06 14:48:00'], ['4', 'daniel', '2025-06-07 10:15:00'], ['5', 'emily', '2025-06-07 18:00:00']]

### Q25 [complex] PASS - 销售额最高的商品占总销售额的百分比是多少？
- 标准SQL: `SELECT p.name, SUM(oi.quantity*oi.unit_price)*100.0/(SELECT SUM(quantity*unit_price) FROM order_items) AS pct FROM products p JOIN order_items oi ON oi.product_id=p.id GROUP BY p.id, p.name ORDER BY pct DESC LIMIT 1`
- Agent SQL: `SELECT p.name, SUM(oi.quantity * oi.unit_price) AS sales, SUM(oi.quantity * oi.unit_price) * 100.0 / (SELECT SUM(quantity * unit_price) FROM order_items) AS pct FROM products p JOIN order_items oi ON oi.product_id = p.id GROUP BY p.id, p.name ORDER BY sales DESC LIMIT 1`
- 期望结果: [['笔记本电脑', 43.67083078535861]]
- 实际结果: [['笔记本电脑', '4999.00', '43.6708307853586092425963134445706298593517952301913165021402988']]
