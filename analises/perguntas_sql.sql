SELECT COUNT(*) AS entregas_entregues,
       SUM(entregue_no_prazo) AS no_prazo,
       ROUND(SUM(entregue_no_prazo) / COUNT(*) * 100, 1) AS taxa_on_time_pct
FROM entregas
WHERE status IN ('Entregue no prazo', 'Entregue com atraso')
;
SELECT regiao,
       COUNT(*) AS entregas,
       ROUND(SUM(entregue_no_prazo) / COUNT(*) * 100, 1) AS taxa_on_time_pct
FROM entregas
WHERE status IN ('Entregue no prazo', 'Entregue com atraso')
GROUP BY regiao
ORDER BY taxa_on_time_pct
;
SELECT regiao, ROUND(AVG(dias_atraso), 1) AS atraso_medio_dias
FROM entregas
WHERE status = 'Entregue com atraso'
GROUP BY regiao
ORDER BY atraso_medio_dias DESC
;
SELECT tipo_veiculo,
       ROUND(AVG(custo_total / distancia_km), 2) AS custo_medio_por_km
FROM entregas
GROUP BY tipo_veiculo
ORDER BY custo_medio_por_km
;
SELECT destino,
       COUNT(*) AS entregas,
       ROUND(SUM(entregue_no_prazo) / COUNT(*) * 100, 1) AS taxa_on_time_pct
FROM entregas
WHERE status IN ('Entregue no prazo', 'Entregue com atraso')
GROUP BY destino
HAVING COUNT(*) >= 30
ORDER BY taxa_on_time_pct
LIMIT 5
;
SELECT mes_saida, COUNT(*) AS total
FROM entregas
GROUP BY mes_saida
ORDER BY total DESC
LIMIT 5
;
SELECT COUNT(*) AS em_transito,
       SUM(data_prevista < CURDATE()) AS previsao_vencida
FROM entregas
WHERE status = 'Em trânsito'
;
SELECT YEAR(data_saida) AS ano,
       ROUND(SUM(custo_total), 2) AS custo_total
FROM entregas
GROUP BY ano
;
SELECT motorista,
       COUNT(*) AS atrasos,
       ROUND(AVG(dias_atraso), 1) AS atraso_medio
FROM entregas
WHERE status = 'Entregue com atraso'
GROUP BY motorista
ORDER BY atrasos DESC
LIMIT 5
;
SELECT tipo_veiculo,
       ROUND(AVG(peso_kg), 0) AS peso_medio_kg,
       COUNT(*) AS entregas
FROM entregas
GROUP BY tipo_veiculo
;
