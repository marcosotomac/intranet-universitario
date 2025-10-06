-- ================================================================
-- CONSULTAS ATHENA PARA INTRANET UNIVERSITARIO
-- ================================================================

-- 1. CONSULTA: Resumen de usuarios por rol
-- Combina usuarios y roles para obtener estadísticas por tipo de usuario
CREATE OR REPLACE VIEW vista_usuarios_por_rol AS
SELECT 
    r.nombre as rol_nombre,
    r.descripcion as rol_descripcion,
    COUNT(u.id) as total_usuarios,
    COUNT(CASE WHEN u.fecha_creacion >= date_add('day', -30, current_date) THEN 1 END) as usuarios_ultimo_mes,
    MIN(u.fecha_creacion) as primer_registro,
    MAX(u.fecha_creacion) as ultimo_registro
FROM intranet_analytics.usuarios u
JOIN intranet_analytics.roles r ON u.rol_id = r.id
GROUP BY r.id, r.nombre, r.descripcion
ORDER BY total_usuarios DESC;

-- 2. CONSULTA: Análisis de matrículas por curso
-- Une cursos y matrículas para analizar popularidad y tendencias
CREATE OR REPLACE VIEW vista_matriculas_por_curso AS
SELECT 
    c.codigo as curso_codigo,
    c.nombre as curso_nombre,
    c.creditos,
    COUNT(m.id) as total_matriculas,
    COUNT(CASE WHEN m.estado = 'activa' THEN 1 END) as matriculas_activas,
    COUNT(CASE WHEN m.fecha_matricula >= date_add('month', -1, current_date) THEN 1 END) as matriculas_mes_actual,
    ROUND(AVG(c.creditos), 2) as promedio_creditos,
    MIN(m.fecha_matricula) as primera_matricula,
    MAX(m.fecha_matricula) as ultima_matricula
FROM intranet_analytics.cursos c
LEFT JOIN intranet_analytics.matriculas m ON c.id = m.curso_id
GROUP BY c.id, c.codigo, c.nombre, c.creditos
ORDER BY total_matriculas DESC;

-- 3. CONSULTA: Actividad de biblioteca por categoría
-- Analiza préstamos de libros agrupados por categoría
SELECT 
    l.categoria,
    COUNT(DISTINCT l.id) as total_libros,
    COUNT(p.id) as total_prestamos,
    COUNT(CASE WHEN p.estado = 'activo' THEN 1 END) as prestamos_activos,
    COUNT(CASE WHEN p.fecha_prestamo >= date_add('month', -1, current_date) THEN 1 END) as prestamos_mes_actual,
    ROUND(
        CAST(COUNT(p.id) AS DOUBLE) / NULLIF(COUNT(DISTINCT l.id), 0), 2
    ) as ratio_prestamos_por_libro,
    AVG(date_diff('day', p.fecha_prestamo, p.fecha_devolucion)) as promedio_dias_prestamo
FROM intranet_analytics.libros l
LEFT JOIN intranet_analytics.prestamos p ON l.id = p.libro_id
GROUP BY l.categoria
ORDER BY total_prestamos DESC;

-- 4. CONSULTA: Dashboard ejecutivo - métricas principales
-- Combina datos de todos los sistemas para vista ejecutiva
WITH metricas_usuarios AS (
    SELECT 
        COUNT(*) as total_usuarios,
        COUNT(CASE WHEN fecha_creacion >= date_add('month', -1, current_date) THEN 1 END) as nuevos_usuarios_mes
    FROM intranet_analytics.usuarios
),
metricas_academicas AS (
    SELECT 
        COUNT(DISTINCT c.id) as total_cursos,
        COUNT(m.id) as total_matriculas,
        COUNT(CASE WHEN m.estado = 'activa' THEN 1 END) as matriculas_activas,
        COUNT(CASE WHEN m.fecha_matricula >= date_add('month', -1, current_date) THEN 1 END) as matriculas_mes_actual
    FROM intranet_analytics.cursos c
    LEFT JOIN intranet_analytics.matriculas m ON c.id = m.curso_id
),
metricas_biblioteca AS (
    SELECT 
        COUNT(DISTINCT l.id) as total_libros,
        COUNT(p.id) as total_prestamos,
        COUNT(CASE WHEN p.estado = 'activo' THEN 1 END) as prestamos_activos,
        COUNT(CASE WHEN p.fecha_prestamo >= date_add('month', -1, current_date) THEN 1 END) as prestamos_mes_actual
    FROM intranet_analytics.libros l
    LEFT JOIN intranet_analytics.prestamos p ON l.id = p.libro_id
)
SELECT 
    current_date as fecha_reporte,
    -- Métricas de usuarios
    mu.total_usuarios,
    mu.nuevos_usuarios_mes,
    -- Métricas académicas
    ma.total_cursos,
    ma.total_matriculas,
    ma.matriculas_activas,
    ma.matriculas_mes_actual,
    -- Métricas de biblioteca
    mb.total_libros,
    mb.total_prestamos,
    mb.prestamos_activos,
    mb.prestamos_mes_actual,
    -- Ratios calculados
    ROUND(CAST(ma.total_matriculas AS DOUBLE) / NULLIF(mu.total_usuarios, 0), 2) as ratio_matriculas_por_usuario,
    ROUND(CAST(mb.total_prestamos AS DOUBLE) / NULLIF(mu.total_usuarios, 0), 2) as ratio_prestamos_por_usuario
FROM metricas_usuarios mu
CROSS JOIN metricas_academicas ma
CROSS JOIN metricas_biblioteca mb;

-- ================================================================
-- CONSULTAS ADICIONALES PARA ANÁLISIS ESPECÍFICOS
-- ================================================================

-- 5. Top 10 libros más prestados
SELECT 
    l.titulo,
    l.autor,
    l.categoria,
    COUNT(p.id) as total_prestamos,
    COUNT(CASE WHEN p.estado = 'activo' THEN 1 END) as prestamos_activos,
    MAX(p.fecha_prestamo) as ultimo_prestamo
FROM intranet_analytics.libros l
INNER JOIN intranet_analytics.prestamos p ON l.id = p.libro_id
GROUP BY l.id, l.titulo, l.autor, l.categoria
ORDER BY total_prestamos DESC
LIMIT 10;

-- 6. Análisis temporal de matrículas
SELECT 
    date_format(m.fecha_matricula, '%Y-%m') as mes_anio,
    COUNT(*) as total_matriculas,
    COUNT(DISTINCT m.estudiante_id) as estudiantes_unicos,
    COUNT(DISTINCT m.curso_id) as cursos_unicos,
    ROUND(AVG(c.creditos), 2) as promedio_creditos
FROM intranet_analytics.matriculas m
JOIN intranet_analytics.cursos c ON m.curso_id = c.id
WHERE m.fecha_matricula >= date_add('year', -2, current_date)
GROUP BY date_format(m.fecha_matricula, '%Y-%m')
ORDER BY mes_anio DESC;

-- 7. Usuarios más activos en biblioteca
SELECT 
    u.nombre as usuario_nombre,
    u.email,
    r.nombre as rol,
    COUNT(p.id) as total_prestamos,
    COUNT(CASE WHEN p.estado = 'activo' THEN 1 END) as prestamos_activos,
    MIN(p.fecha_prestamo) as primer_prestamo,
    MAX(p.fecha_prestamo) as ultimo_prestamo,
    COUNT(DISTINCT l.categoria) as categorias_prestadas
FROM intranet_analytics.usuarios u
JOIN intranet_analytics.roles r ON u.rol_id = r.id
JOIN intranet_analytics.prestamos p ON u.id = p.usuario_id
JOIN intranet_analytics.libros l ON p.libro_id = l.id
GROUP BY u.id, u.nombre, u.email, r.nombre
HAVING COUNT(p.id) >= 5
ORDER BY total_prestamos DESC
LIMIT 20;

-- 8. Análisis de rendimiento por curso (requiere tabla de notas)
SELECT 
    c.codigo as curso_codigo,
    c.nombre as curso_nombre,
    COUNT(m.id) as total_matriculas,
    COUNT(CASE WHEN m.estado = 'completada' THEN 1 END) as matriculas_completadas,
    ROUND(
        CAST(COUNT(CASE WHEN m.estado = 'completada' THEN 1 END) AS DOUBLE) / 
        NULLIF(COUNT(m.id), 0) * 100, 2
    ) as tasa_completacion_pct
FROM intranet_analytics.cursos c
LEFT JOIN intranet_analytics.matriculas m ON c.id = m.curso_id
GROUP BY c.id, c.codigo, c.nombre
HAVING COUNT(m.id) > 0
ORDER BY tasa_completacion_pct DESC, total_matriculas DESC;

-- ================================================================
-- MANTENIMIENTO Y UTILIDADES
-- ================================================================

-- Consulta para verificar la frescura de los datos
SELECT 
    'usuarios' as tabla,
    MAX(fecha_ingesta) as ultima_actualizacion,
    COUNT(*) as total_registros
FROM intranet_analytics.usuarios
UNION ALL
SELECT 
    'cursos' as tabla,
    MAX(fecha_ingesta) as ultima_actualizacion,
    COUNT(*) as total_registros
FROM intranet_analytics.cursos
UNION ALL
SELECT 
    'libros' as tabla,
    MAX(fecha_ingesta) as ultima_actualizacion,
    COUNT(*) as total_registros
FROM intranet_analytics.libros
ORDER BY tabla;

-- Consulta para verificar particiones
SELECT 
    table_name,
    partition_key,
    COUNT(*) as total_partitions
FROM information_schema.partitions 
WHERE table_schema = 'intranet_analytics'
GROUP BY table_name, partition_key
ORDER BY table_name;