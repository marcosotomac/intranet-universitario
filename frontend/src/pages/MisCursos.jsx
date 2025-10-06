import React, { useState, useEffect } from "react";
import { cursosService } from "../services/microservices";

const MisCursos = () => {
  const [cursos, setCursos] = useState([]);
  const [matriculas, setMatriculas] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [cursosData, matriculasData] = await Promise.all([
          cursosService.getCursos(),
          cursosService.getMatriculas(),
        ]);
        setCursos(cursosData);
        setMatriculas(matriculasData);
      } catch (error) {
        console.error("Error fetching data:", error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="text-lg">Cargando...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="card">
        <h1 className="text-2xl font-bold text-gray-900 mb-6">Mis Cursos</h1>

        <div className="mb-6">
          <h2 className="text-lg font-semibold mb-4">Cursos Matriculados</h2>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
            {matriculas.map((matricula, index) => (
              <div
                key={index}
                className="bg-blue-50 p-4 rounded-lg border border-blue-200"
              >
                <h3 className="font-semibold text-blue-900">
                  Curso {matricula.cursoId}
                </h3>
                <p className="text-sm text-blue-700">
                  Estado: {matricula.estado}
                </p>
                <p className="text-sm text-blue-700">
                  Fecha:{" "}
                  {new Date(matricula.fechaMatricula).toLocaleDateString()}
                </p>
                <div className="mt-2">
                  <span className="inline-block bg-blue-100 text-blue-800 text-xs px-2 py-1 rounded">
                    Matriculado
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div>
          <h2 className="text-lg font-semibold mb-4">
            Todos los Cursos Disponibles
          </h2>
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Curso
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Descripción
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Créditos
                  </th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                    Acciones
                  </th>
                </tr>
              </thead>
              <tbody className="bg-white divide-y divide-gray-200">
                {cursos.map((curso) => (
                  <tr key={curso.id}>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm font-medium text-gray-900">
                        {curso.nombre}
                      </div>
                      <div className="text-sm text-gray-500">
                        {curso.codigo}
                      </div>
                    </td>
                    <td className="px-6 py-4">
                      <div className="text-sm text-gray-900">
                        {curso.descripcion}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap">
                      <div className="text-sm text-gray-900">
                        {curso.creditos}
                      </div>
                    </td>
                    <td className="px-6 py-4 whitespace-nowrap text-sm font-medium">
                      <button className="text-blue-600 hover:text-blue-900">
                        Ver Detalles
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};

export default MisCursos;
