import React, { useState, useEffect } from "react";
import {
  Chart as ChartJS,
  ArcElement,
  Tooltip,
  Legend,
  CategoryScale,
  LinearScale,
  BarElement,
} from "chart.js";
import { Doughnut, Bar } from "react-chartjs-2";
import { analyticsService } from "../services/microservices";

ChartJS.register(
  ArcElement,
  Tooltip,
  Legend,
  CategoryScale,
  LinearScale,
  BarElement
);

const Analytics = () => {
  const [kpis, setKpis] = useState({});
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchAnalytics = async () => {
      try {
        const data = await analyticsService.getKPIs();
        setKpis(data);
      } catch (error) {
        console.error("Error fetching analytics:", error);
        // Datos de ejemplo para demostración
        setKpis({
          totalEstudiantes: 1250,
          totalCursos: 85,
          totalPrestamos: 342,
          promedioNotas: 16.5,
        });
      } finally {
        setLoading(false);
      }
    };

    fetchAnalytics();
  }, []);

  const estudiantesData = {
    labels: ["Activos", "Inactivos", "Graduados"],
    datasets: [
      {
        data: [850, 200, 200],
        backgroundColor: ["#10B981", "#F59E0B", "#6B7280"],
        hoverBackgroundColor: ["#059669", "#D97706", "#4B5563"],
      },
    ],
  };

  const cursosData = {
    labels: ["Matemáticas", "Programación", "Física", "Química", "Inglés"],
    datasets: [
      {
        label: "Estudiantes Matriculados",
        data: [120, 95, 80, 65, 110],
        backgroundColor: "rgba(59, 130, 246, 0.8)",
        borderColor: "rgba(59, 130, 246, 1)",
        borderWidth: 1,
      },
    ],
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="text-lg">Cargando analytics...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="card">
        <h1 className="text-2xl font-bold text-gray-900 mb-6">
          Analytics e Inteligencia de Negocios
        </h1>

        {/* KPIs Principales */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <div className="bg-gradient-to-r from-blue-500 to-blue-600 p-6 rounded-lg text-white">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-blue-100 text-sm">Total Estudiantes</p>
                <p className="text-3xl font-bold">
                  {kpis.totalEstudiantes || 1250}
                </p>
              </div>
              <div className="text-blue-200">
                <svg
                  className="w-8 h-8"
                  fill="currentColor"
                  viewBox="0 0 20 20"
                >
                  <path d="M13 6a3 3 0 11-6 0 3 3 0 016 0zM18 8a2 2 0 11-4 0 2 2 0 014 0zM14 15a4 4 0 00-8 0v3h8v-3z" />
                </svg>
              </div>
            </div>
          </div>

          <div className="bg-gradient-to-r from-green-500 to-green-600 p-6 rounded-lg text-white">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-green-100 text-sm">Total Cursos</p>
                <p className="text-3xl font-bold">{kpis.totalCursos || 85}</p>
              </div>
              <div className="text-green-200">
                <svg
                  className="w-8 h-8"
                  fill="currentColor"
                  viewBox="0 0 20 20"
                >
                  <path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
              </div>
            </div>
          </div>

          <div className="bg-gradient-to-r from-purple-500 to-purple-600 p-6 rounded-lg text-white">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-purple-100 text-sm">Préstamos Biblioteca</p>
                <p className="text-3xl font-bold">
                  {kpis.totalPrestamos || 342}
                </p>
              </div>
              <div className="text-purple-200">
                <svg
                  className="w-8 h-8"
                  fill="currentColor"
                  viewBox="0 0 20 20"
                >
                  <path d="M9 4.804A7.968 7.968 0 005.5 4c-1.255 0-2.443.29-3.5.804v10A7.969 7.969 0 015.5 14c1.669 0 3.218.51 4.5 1.385A7.962 7.962 0 0114.5 14c1.255 0 2.443.29 3.5.804v-10A7.968 7.968 0 0014.5 4c-1.255 0-2.443.29-3.5.804V12a1 1 0 11-2 0V4.804z" />
                </svg>
              </div>
            </div>
          </div>

          <div className="bg-gradient-to-r from-yellow-500 to-yellow-600 p-6 rounded-lg text-white">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-yellow-100 text-sm">Promedio Notas</p>
                <p className="text-3xl font-bold">
                  {kpis.promedioNotas || 16.5}
                </p>
              </div>
              <div className="text-yellow-200">
                <svg
                  className="w-8 h-8"
                  fill="currentColor"
                  viewBox="0 0 20 20"
                >
                  <path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z" />
                </svg>
              </div>
            </div>
          </div>
        </div>

        {/* Gráficos */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          <div className="bg-white p-6 rounded-lg border border-gray-200">
            <h3 className="text-lg font-semibold mb-4">
              Distribución de Estudiantes
            </h3>
            <div className="h-64 flex items-center justify-center">
              <Doughnut
                data={estudiantesData}
                options={{
                  responsive: true,
                  maintainAspectRatio: false,
                  plugins: {
                    legend: {
                      position: "bottom",
                    },
                  },
                }}
              />
            </div>
          </div>

          <div className="bg-white p-6 rounded-lg border border-gray-200">
            <h3 className="text-lg font-semibold mb-4">Cursos Más Populares</h3>
            <div className="h-64">
              <Bar
                data={cursosData}
                options={{
                  responsive: true,
                  maintainAspectRatio: false,
                  plugins: {
                    legend: {
                      display: false,
                    },
                  },
                  scales: {
                    y: {
                      beginAtZero: true,
                    },
                  },
                }}
              />
            </div>
          </div>
        </div>

        {/* Tabla de Métricas Detalladas */}
        <div className="mt-8">
          <h3 className="text-lg font-semibold mb-4">Métricas Detalladas</h3>
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Métrica
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Valor Actual
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Mes Anterior
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Variación
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                <tr>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                    Nuevas Matrículas
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    125
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    98
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-green-600">
                    +27.6%
                  </td>
                </tr>
                <tr>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                    Libros Prestados
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    342
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    298
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-green-600">
                    +14.8%
                  </td>
                </tr>
                <tr>
                  <td className="px-6 py-4 whitespace-nowrap text-sm font-medium text-gray-900">
                    Tasa de Aprobación
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    87.5%
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                    85.2%
                  </td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-green-600">
                    +2.3%
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Analytics;
