# NL2SQL 评测报告 - baseline (改前基线)

执行准确率（结果集一致判定, 忽略行序/列名, 容忍多余id列）: **20/25 = 80.0%**

- simple: 7/8 = 87.5%
- medium: 8/9 = 88.9%
- complex: 5/8 = 62.5%

## 错误分类

- 口径理解错（擅自加状态过滤）: Q7, Q25
- 术语缺失（要求澄清/未生成SQL）: Q16 客单价, Q19 GMV, Q20 复购用户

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
- Agent SQL: `SELECT id, name, stock, price, created_at FROM products WHERE stock < 10`
- 期望结果: []
- 实际结果: []

### Q5 [simple] PASS - 已完成订单的总金额是多少？
- 标准SQL: `SELECT SUM(total_amount) FROM orders WHERE status='completed'`
- Agent SQL: `SELECT SUM(total_amount) FROM orders WHERE status = 'completed'`
- 期望结果: [[11142.0]]
- 实际结果: [['11142.00']]

### Q6 [simple] PASS - 一共有多少个商品分类？
- 标准SQL: `SELECT COUNT(*) FROM categories`
- Agent SQL: `SELECT COUNT(*) AS total_categories FROM categories`
- 期望结果: [[5]]
- 实际结果: [['5']]

### Q7 [simple] FAIL - 平均每单金额是多少？
- 错误类型: 口径理解错: 擅自加 status=completed 过滤
- 标准SQL: `SELECT AVG(total_amount) FROM orders`
- Agent SQL: `SELECT SUM(total_amount) / COUNT(*) AS avg_order_amount FROM orders WHERE status = 'completed'`
- 期望结果: [[1179.9]]
- 实际结果: [['1857.0000000000000000000000000000000000000000']]

### Q8 [simple] PASS - 最近一笔订单是什么时间下的？
- 标准SQL: `SELECT MAX(order_date) FROM orders`
- Agent SQL: `SELECT order_date FROM orders ORDER BY order_date DESC LIMIT 1`
- 期望结果: [['2025-06-07 18:00:00']]
- 实际结果: [['2025-06-07 18:00:00']]

### Q9 [medium] PASS - 每个用户下了多少单？包括没下过单的用户
- 标准SQL: `SELECT u.username, COUNT(o.id) FROM users u LEFT JOIN orders o ON o.user_id=u.id GROUP BY u.id, u.username`
- Agent SQL: `SELECT u.id AS user_id, u.username, COUNT(o.id) AS order_count
FROM users u
LEFT JOIN orders o ON u.id = o.user_id
GROUP BY u.id, u.username
ORDER BY u.id`
- 期望结果: [['alice', 2], ['bob', 2], ['cathy', 2], ['daniel', 2], ['emily', 2]]
- 实际结果: [['1', 'alice', '2'], ['2', 'bob', '2'], ['3', 'cathy', '2'], ['4', 'daniel', '2'], ['5', 'emily', '2']]

### Q10 [medium] PASS - 消费金额最高的5个用户是谁？
- 标准SQL: `SELECT u.username, SUM(o.total_amount) AS amt FROM users u JOIN orders o ON o.user_id=u.id GROUP BY u.id, u.username ORDER BY amt DESC LIMIT 5`
- Agent SQL: `SELECT u.id, u.username, SUM(o.total_amount) AS total_spent FROM users u JOIN orders o ON o.user_id = u.id GROUP BY u.id, u.username ORDER BY total_spent DESC LIMIT 5`
- 期望结果: [['emily', 5242.0], ['alice', 3902.0], ['cathy', 1728.0], ['daniel', 464.0], ['bob', 463.0]]
- 实际结果: [['5', 'emily', '5242.00'], ['1', 'alice', '3902.00'], ['3', 'cathy', '1728.00'], ['4', 'daniel', '464.00'], ['2', 'bob', '463.00']]

### Q11 [medium] PASS - 购买数量最高的商品是什么？
- 标准SQL: `SELECT p.name, SUM(oi.quantity) AS qty FROM products p JOIN order_items oi ON oi.product_id=p.id GROUP BY p.id, p.name ORDER BY qty DESC LIMIT 1`
- Agent SQL: `SELECT p.id, p.name, SUM(oi.quantity) AS total_quantity FROM order_items oi JOIN products p ON oi.product_id = p.id GROUP BY p.id, p.name ORDER BY total_quantity DESC LIMIT 1`
- 期望结果: [['牛奶', 9]]
- 实际结果: [['5', '牛奶', '9']]

### Q12 [medium] PASS - 每个分类下有多少个商品？
- 标准SQL: `SELECT c.name, COUNT(pc.product_id) FROM categories c LEFT JOIN product_categories pc ON pc.category_id=c.id GROUP BY c.id, c.name`
- Agent SQL: `SELECT c.name AS category_name, COUNT(pc.product_id) AS product_count FROM categories c LEFT JOIN product_categories pc ON c.id = pc.category_id GROUP BY c.id, c.name`
- 期望结果: [['电子产品', 3], ['服装', 2], ['图书', 2], ['家居用品', 2], ['食品', 2]]
- 实际结果: [['电子产品', '3'], ['服装', '2'], ['图书', '2'], ['家居用品', '2'], ['食品', '2']]

### Q13 [medium] PASS - 哪个商品出现在订单明细里的次数最多？
- 标准SQL: `SELECT p.name, COUNT(*) AS cnt FROM products p JOIN order_items oi ON oi.product_id=p.id GROUP BY p.id, p.name ORDER BY cnt DESC LIMIT 1`
- Agent SQL: `SELECT p.id, p.name, COUNT(*) AS appear_count
FROM order_items oi
JOIN products p ON oi.product_id = p.id
GROUP BY p.id, p.name
ORDER BY appear_count DESC, p.id ASC
LIMIT 1`
- 期望结果: [['牛奶', 4]]
- 实际结果: [['5', '牛奶', '4']]

### Q14 [medium] PASS - 已取消订单涉及多少个不同用户？
- 标准SQL: `SELECT COUNT(DISTINCT user_id) FROM orders WHERE status='cancelled'`
- Agent SQL: `SELECT COUNT(DISTINCT user_id) AS cancelled_user_count FROM orders WHERE status = 'cancelled'`
- 期望结果: [[1]]
- 实际结果: [['1']]

### Q15 [medium] PASS - 每个月的订单数和总金额是多少？
- 标准SQL: `SELECT FORMATDATETIME(order_date,'yyyy-MM') AS m, COUNT(*), SUM(total_amount) FROM orders GROUP BY m ORDER BY m`
- Agent SQL: `SELECT FORMATDATETIME(order_date, 'yyyy-MM') AS order_month, COUNT(*) AS order_count, SUM(total_amount) AS total_amount FROM orders GROUP BY FORMATDATETIME(order_date, 'yyyy-MM') ORDER BY order_month`
- 期望结果: [['2025-06', 10, 11799.0]]
- 实际结果: [['2025-06', '10', '11799.00']]

### Q16 [medium] FAIL - 客单价最高的用户是谁？
- 错误类型: 术语缺失: 客单价未定义, 未生成SQL
- 标准SQL: `SELECT u.username, SUM(o.total_amount)/COUNT(o.id) AS aov FROM users u JOIN orders o ON o.user_id=u.id GROUP BY u.id, u.username ORDER BY aov DESC LIMIT 1`
- Agent SQL: `None`
- 期望结果: [['emily', 2621.0]]
- 实际结果: None

### Q17 [medium] PASS - 从没被购买过的商品有哪些？
- 标准SQL: `SELECT p.name FROM products p LEFT JOIN order_items oi ON oi.product_id=p.id WHERE oi.id IS NULL`
- Agent SQL: `SELECT p.id, p.name FROM products p LEFT JOIN order_items oi ON p.id = oi.product_id WHERE oi.product_id IS NULL`
- 期望结果: [['沙发']]
- 实际结果: [['7', '沙发']]

### Q18 [complex] PASS - 销售额最高的商品分类是什么？
- 标准SQL: `SELECT c.name, SUM(oi.quantity*oi.unit_price) AS amt FROM categories c JOIN product_categories pc ON pc.category_id=c.id JOIN order_items oi ON oi.product_id=pc.product_id GROUP BY c.id, c.name ORDER BY amt DESC LIMIT 1`
- Agent SQL: `SELECT c.name, SUM(oi.quantity * oi.unit_price) AS sales_amount
FROM order_items oi
JOIN orders o ON oi.order_id = o.id
JOIN product_categories pc ON oi.product_id = pc.product_id
JOIN categories c ON pc.category_id = c.id
WHERE o.status = 'completed'
GROUP BY c.id, c.name
ORDER BY sales_amount DESC
LIMIT 1`
- 期望结果: [['电子产品', 9196.0]]
- 实际结果: [['电子产品', '9196.00']]

### Q19 [complex] FAIL - GMV是多少？
- 错误类型: 术语缺失: GMV未定义, 要求澄清口径
- 标准SQL: `SELECT SUM(total_amount) FROM orders WHERE status IN ('completed','pending')`
- Agent SQL: `None`
- 期望结果: [[11734.0]]
- 实际结果: None

### Q20 [complex] FAIL - 复购用户有多少个？
- 错误类型: 术语缺失: 复购未定义, 未生成SQL
- 标准SQL: `SELECT COUNT(*) FROM (SELECT user_id FROM orders GROUP BY user_id HAVING COUNT(*)>=2) t`
- Agent SQL: `None`
- 期望结果: [[5]]
- 实际结果: None

### Q21 [complex] PASS - 每个分类的平均商品价格是多少？
- 标准SQL: `SELECT c.name, AVG(p.price) FROM categories c JOIN product_categories pc ON pc.category_id=c.id JOIN products p ON p.id=pc.product_id GROUP BY c.id, c.name`
- Agent SQL: `SELECT c.name AS category_name, AVG(p.price) AS avg_price
FROM categories c
JOIN product_categories pc ON pc.category_id = c.id
JOIN products p ON p.id = pc.product_id
GROUP BY c.id, c.name`
- 期望结果: [['电子产品', 2865.6666666666665], ['服装', 244.0], ['图书', 54.0], ['家居用品', 1599.0], ['食品', 20.0]]
- 实际结果: [['电子产品', '2865.666666666667'], ['服装', '244.000000000000'], ['图书', '54.000000000000'], ['家居用品', '1599.000000000000'], ['食品', '20.000000000000']]

### Q22 [complex] PASS - 购买过电子产品分类商品的用户有多少？
- 标准SQL: `SELECT COUNT(DISTINCT o.user_id) FROM orders o JOIN order_items oi ON oi.order_id=o.id JOIN product_categories pc ON pc.product_id=oi.product_id JOIN categories c ON c.id=pc.category_id WHERE c.name='电子产品'`
- Agent SQL: `SELECT COUNT(DISTINCT o.user_id) FROM orders o JOIN order_items oi ON oi.order_id = o.id JOIN product_categories pc ON pc.product_id = oi.product_id JOIN categories c ON c.id = pc.category_id WHERE c.name = '电子产品'`
- 期望结果: [[3]]
- 实际结果: [['3']]

### Q23 [complex] PASS - 订单金额高于平均订单金额的订单有多少单？
- 标准SQL: `SELECT COUNT(*) FROM orders WHERE total_amount > (SELECT AVG(total_amount) FROM orders)`
- Agent SQL: `SELECT COUNT(*) AS order_count FROM orders WHERE total_amount > (SELECT AVG(total_amount) FROM orders)`
- 期望结果: [[3]]
- 实际结果: [['3']]

### Q24 [complex] PASS - 每个用户最近一次下单时间是什么时候？
- 标准SQL: `SELECT u.username, MAX(o.order_date) FROM users u LEFT JOIN orders o ON o.user_id=u.id GROUP BY u.id, u.username`
- Agent SQL: `SELECT u.id AS user_id, u.username, MAX(o.order_date) AS last_order_time FROM users u LEFT JOIN orders o ON o.user_id = u.id GROUP BY u.id, u.username`
- 期望结果: [['alice', '2025-06-05 21:03:00'], ['bob', '2025-06-06 08:10:00'], ['cathy', '2025-06-06 14:48:00'], ['daniel', '2025-06-07 10:15:00'], ['emily', '2025-06-07 18:00:00']]
- 实际结果: [['1', 'alice', '2025-06-05 21:03:00'], ['2', 'bob', '2025-06-06 08:10:00'], ['3', 'cathy', '2025-06-06 14:48:00'], ['4', 'daniel', '2025-06-07 10:15:00'], ['5', 'emily', '2025-06-07 18:00:00']]

### Q25 [complex] FAIL - 销售额最高的商品占总销售额的百分比是多少？
- 错误类型: 口径理解错: 擅自加 completed 过滤且未返回商品名
- 标准SQL: `SELECT p.name, SUM(oi.quantity*oi.unit_price)*100.0/(SELECT SUM(quantity*unit_price) FROM order_items) AS pct FROM products p JOIN order_items oi ON oi.product_id=p.id GROUP BY p.id, p.name ORDER BY pct DESC LIMIT 1`
- Agent SQL: `SELECT CAST(MAX(product_sales) AS DECIMAL(18,6)) * 100.0 / SUM(product_sales) AS percentage
FROM (
    SELECT oi.product_id, SUM(oi.quantity * oi.unit_price) AS product_sales
    FROM order_items oi
    JOIN orders o ON oi.order_id = o.id
    WHERE o.status = 'completed'
    GROUP BY oi.product_id
) t`
- 期望结果: [['笔记本电脑', 43.67083078535861]]
- 实际结果: [['45.7825808224196354977562047806575693744848429343346460298562139390054034252220899349757']]
