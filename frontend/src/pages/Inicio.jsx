import React, { useState, useEffect } from "react";
import { Calendar, Users, BookOpen, TrendingUp } from "lucide-react";
import { orquestadorService } from "../services/microservices";

const Inicio = () => {
  const [estadisticas, setEstadisticas] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchEstadisticas = async () => {
      try {
        const response = await orquestadorService.getEstadisticasGenerales();
        setEstadisticas(response.data);
      } catch (error) {
        console.error("Error fetching statistics:", error);
      } finally {
        setLoading(false);
      }
    };

    fetchEstadisticas();
  }, []);

  const comunicados = [
    {
      id: 1,
      titulo: "Convocatoria Becas de Excelencia Académica 2024",
      fecha: "2024-03-15",
      prioridad: "alta",
      descripcion:
        "Se abre convocatoria para becas de excelencia académica para estudiantes destacados.",
    },
    {
      id: 2,
      titulo: "Congreso Internacional de Ingeniería",
      fecha: "2024-03-20",
      prioridad: "media",
      descripcion:
        "Invitación al congreso internacional de ingeniería que se realizará en abril.",
    },
    {
      id: 3,
      titulo: "Actualización del Sistema Académico",
      fecha: "2024-03-22",
      prioridad: "baja",
      descripcion:
        "Mantenimiento programado del sistema académico este fin de semana.",
    },
  ];

  const eventos = [
    {
      id: 1,
      titulo: "Feria de Empleabilidad",
      fecha: "2024-04-05",
      ubicacion: "Auditorio Principal",
      tipo: "Académico",
    },
    {
      id: 2,
      titulo: "Semana Cultural 2024",
      fecha: "2024-04-12",
      ubicacion: "Campus Universitario",
      tipo: "Cultural",
    },
    {
      id: 3,
      titulo: "Conferencia de Investigación",
      fecha: "2024-04-18",
      ubicacion: "Sala de Conferencias",
      tipo: "Investigación",
    },
  ];

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Welcome Section */}
      <div className="card">
        <h1 className="text-2xl font-bold text-gray-900 mb-2">
          ¡Bienvenido a tu Intranet Universitario!
        </h1>
        <p className="text-gray-600">
          Accede a toda la información académica, servicios universitarios y
          mantente al día con las últimas noticias.
        </p>
      </div>

      {/* Statistics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="card">
          <div className="flex items-center">
            <div className="p-3 bg-blue-100 rounded-lg">
              <Users className="w-6 h-6 text-blue-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">
                Usuarios Activos
              </p>
              <p className="text-2xl font-bold text-gray-900">
                {estadisticas?.usuarios_activos || "0"}
              </p>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center">
            <div className="p-3 bg-green-100 rounded-lg">
              <BookOpen className="w-6 h-6 text-green-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">
                Cursos Disponibles
              </p>
              <p className="text-2xl font-bold text-gray-900">
                {estadisticas?.cursos_disponibles || "0"}
              </p>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center">
            <div className="p-3 bg-purple-100 rounded-lg">
              <BookOpen className="w-6 h-6 text-purple-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">
                Libros Disponibles
              </p>
              <p className="text-2xl font-bold text-gray-900">
                {estadisticas?.libros_disponibles || "0"}
              </p>
            </div>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center">
            <div className="p-3 bg-orange-100 rounded-lg">
              <TrendingUp className="w-6 h-6 text-orange-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">
                Préstamos Activos
              </p>
              <p className="text-2xl font-bold text-gray-900">
                {estadisticas?.prestamos_activos || "0"}
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Comunicados */}
        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
            <Calendar className="w-5 h-5 mr-2 text-primary-600" />
            Comunicados Recientes
          </h2>
          <div className="space-y-4">
            {comunicados.map((comunicado) => (
              <div
                key={comunicado.id}
                className="border-l-4 border-primary-400 pl-4 py-2"
              >
                <div className="flex items-center justify-between mb-1">
                  <h3 className="font-medium text-gray-900 text-sm">
                    {comunicado.titulo}
                  </h3>
                  <span
                    className={`
                    px-2 py-1 text-xs rounded-full
                    ${
                      comunicado.prioridad === "alta"
                        ? "bg-red-100 text-red-800"
                        : comunicado.prioridad === "media"
                        ? "bg-yellow-100 text-yellow-800"
                        : "bg-gray-100 text-gray-800"
                    }
                  `}
                  >
                    {comunicado.prioridad}
                  </span>
                </div>
                <p className="text-sm text-gray-600 mb-1">
                  {comunicado.descripcion}
                </p>
                <p className="text-xs text-gray-500">
                  {new Date(comunicado.fecha).toLocaleDateString("es-ES")}
                </p>
              </div>
            ))}
          </div>
        </div>

        {/* Próximos Eventos */}
        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
            <Calendar className="w-5 h-5 mr-2 text-primary-600" />
            Próximos Eventos
          </h2>
          <div className="space-y-4">
            {eventos.map((evento) => (
              <div
                key={evento.id}
                className="border border-gray-200 rounded-lg p-3 hover:bg-gray-50 transition-colors"
              >
                <div className="flex items-center justify-between mb-2">
                  <h3 className="font-medium text-gray-900 text-sm">
                    {evento.titulo}
                  </h3>
                  <span className="text-xs bg-primary-100 text-primary-800 px-2 py-1 rounded">
                    {evento.tipo}
                  </span>
                </div>
                <p className="text-sm text-gray-600 mb-1">
                  📍 {evento.ubicacion}
                </p>
                <p className="text-xs text-gray-500">
                  📅 {new Date(evento.fecha).toLocaleDateString("es-ES")}
                </p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="card">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">
          Acciones Rápidas
        </h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <button className="btn-primary text-center py-3">Ver Horarios</button>
          <button className="btn-secondary text-center py-3">
            Consultar Notas
          </button>
          <button className="btn-secondary text-center py-3">
            Buscar Libros
          </button>
          <button className="btn-secondary text-center py-3">
            Solicitar Certificado
          </button>
        </div>
      </div>
    </div>
  );
};

export default Inicio;
