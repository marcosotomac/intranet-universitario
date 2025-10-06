import api from "./api";

// MS1 - Usuarios & Roles
export const usuariosService = {
  // Obtener todos los usuarios
  getUsuarios: (params = {}) => api.get("/usuarios", { params }),

  // Obtener usuario por ID
  getUsuario: (id) => api.get(`/usuarios/${id}`),

  // Obtener usuario por email
  getUsuarioByEmail: (email) => api.get(`/usuarios/email/${email}`),

  // Crear usuario
  createUsuario: (userData) => api.post("/usuarios", userData),

  // Actualizar usuario
  updateUsuario: (id, userData) => api.put(`/usuarios/${id}`, userData),

  // Obtener roles de usuario
  getUsuarioRoles: (id) => api.get(`/usuarios/${id}/roles`),

  // Obtener todos los roles
  getRoles: () => api.get("/roles"),

  // Asignar rol a usuario
  assignRolToUsuario: (usuarioRol) => api.post("/usuario-rol", usuarioRol),
};

// MS2 - Cursos & Matrículas
export const cursosService = {
  // Obtener todos los cursos
  getCursos: (params = {}) => api.get("/cursos", { params }),

  // Obtener curso por ID
  getCurso: (id) => api.get(`/cursos/${id}`),

  // Obtener curso por código
  getCursoByCodigo: (codigo) => api.get(`/cursos/codigo/${codigo}`),

  // Obtener cursos por facultad
  getCursosByFacultad: (facultad) => api.get(`/cursos/facultad/${facultad}`),

  // Crear curso
  createCurso: (cursoData) => api.post("/cursos", cursoData),

  // Matrículas
  createMatricula: (matriculaData) => api.post("/matriculas", matriculaData),
  getMatriculasByEstudiante: (estudianteId) =>
    api.get(`/matriculas/estudiante/${estudianteId}`),
  getMatriculasByPeriodo: (periodo) =>
    api.get(`/matriculas/periodo/${periodo}`),
};

// MS3 - Biblioteca
export const bibliotecaService = {
  // Libros
  getLibros: (params = {}) => api.get("/libros", { params }),
  getLibro: (id) => api.get(`/libros/${id}`),
  searchLibros: (query) => api.get("/libros/search", { params: { q: query } }),
  getTopLibros: () => api.get("/libros/top-prestados"),
  createLibro: (libroData) => api.post("/libros", libroData),

  // Préstamos
  createPrestamo: (prestamoData) => api.post("/prestamos", prestamoData),
  getPrestamosByUsuario: (usuarioId) =>
    api.get(`/prestamos/usuario/${usuarioId}`),
  devolverLibro: (prestamoId, observaciones) =>
    api.put(`/prestamos/${prestamoId}/devolver`, { observaciones }),
  getPrestamosVencidos: () => api.get("/prestamos/vencidos"),
};

// MS4 - Orquestador (vista unificada)
export const orquestadorService = {
  // Resumen del estudiante
  getResumenEstudiante: (estudianteId) =>
    api.get(`/estudiante/${estudianteId}/resumen`),

  // Dashboard del docente
  getDashboardDocente: (docenteId) =>
    api.get(`/docente/${docenteId}/dashboard`),

  // Búsqueda unificada de usuarios
  searchUsuarios: (query, limit = 10) =>
    api.get("/usuarios/search", { params: { q: query, limit } }),

  // Estadísticas generales
  getEstadisticasGenerales: () => api.get("/estadisticas/generales"),
};

// MS5 - Analytics
export const analyticsService = {
  // KPIs de aprobación
  getKPIAprobacion: (params = {}) => api.get("/kpi/aprobacion", { params }),

  // KPIs de distribución de notas
  getKPIDistribucionNotas: (params = {}) =>
    api.get("/kpi/distribucion-notas", { params }),

  // KPIs de uso de biblioteca
  getKPIUsoBiblioteca: (params = {}) =>
    api.get("/kpi/uso-biblioteca", { params }),

  // KPIs de engagement con comunicados
  getKPIEngagementComunicados: (params = {}) =>
    api.get("/kpi/engagement-comunicados", { params }),

  // Resumen del dashboard
  getDashboardSummary: () => api.get("/analytics/dashboard-summary"),
};

// Health checks para todos los microservicios
export const healthService = {
  checkMS1: () => api.get("/health"), // A través del orquestador
  checkMS2: () => api.get("/health"),
  checkMS3: () => api.get("/health"),
  checkMS4: () => api.get("/health"),
  checkMS5: () => api.get("/health"),
};
