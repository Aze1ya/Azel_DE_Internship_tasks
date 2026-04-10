SELECT year, COUNT(*) AS book_count, 
ROUND(AVG(CASE currency WHEN 'USD' THEN price
						WHEN 'EUR' THEN price * 1.20 END), 2) AS average_price_usd
FROM sh.books
GROUP BY year
ORDER BY year;