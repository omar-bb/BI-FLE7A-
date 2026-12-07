USE [BI_AGRI_DW];

SELECT
    [id_lot],
    COUNT(*) AS lignes_importees,
    SUM(CASE WHEN [INTERVENTION] = N'pesticide_application' THEN 1 ELSE 0 END) AS pesticides,
    SUM(CASE WHEN [INTERVENTION] = N'fertilizing' THEN 1 ELSE 0 END) AS fertilisation
FROM [stg].[PratiquesBrutes]
GROUP BY [id_lot]
ORDER BY MAX([charge_utc]) DESC;