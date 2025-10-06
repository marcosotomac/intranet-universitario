import React, { useState, useEffect } from "react";
import { bibliotecaService } from "../services/microservices";

const Biblioteca = () => {
  const [libros, setLibros] = useState([]);
  const [prestamos, setPrestamos] = useState([]);
  const [searchTerm, setSearchTerm] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const [librosData, prestamosData] = await Promise.all([
          bibliotecaService.getLibros(),
          bibliotecaService.getPrestamos(),
        ]);
        setLibros(librosData);
        setPrestamos(prestamosData);
      } catch (error) {
        console.error("Error fetching data:", error);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  const filteredLibros = libros.filter(
    (libro) =>
      libro.titulo?.toLowerCase().includes(searchTerm.toLowerCase()) ||
      libro.autor?.toLowerCase().includes(searchTerm.toLowerCase())
  );

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="text-lg">Cargando biblioteca...</div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="card">
        <h1 className="text-2xl font-bold text-gray-900 mb-6">Biblioteca</h1>

        {/* Búsqueda */}
        <div className="mb-6">
          <div className="relative">
            <input
              type="text"
              placeholder="Buscar libros por título o autor..."
              className="input-field pl-10"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
            />
            <div className="absolute inset-y-0 left-0 pl-3 flex items-center pointer-events-none">
              <svg
                className="h-5 w-5 text-gray-400"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
                />
              </svg>
            </div>
          </div>
        </div>

        {/* Mis Préstamos */}
        <div className="mb-8">
          <h2 className="text-lg font-semibold mb-4">Mis Préstamos Activos</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {prestamos.map((prestamo, index) => (
              <div
                key={index}
                className="bg-yellow-50 p-4 rounded-lg border border-yellow-200"
              >
                <h3 className="font-semibold text-yellow-900">
                  Libro ID: {prestamo.libroId}
                </h3>
                <p className="text-sm text-yellow-700">
                  Fecha préstamo:{" "}
                  {new Date(prestamo.fechaPrestamo).toLocaleDateString()}
                </p>
                <p className="text-sm text-yellow-700">
                  Fecha devolución:{" "}
                  {new Date(prestamo.fechaDevolucion).toLocaleDateString()}
                </p>
                <p className="text-sm text-yellow-700">
                  Estado: {prestamo.estado}
                </p>
                <button className="mt-2 text-xs bg-yellow-100 text-yellow-800 px-2 py-1 rounded hover:bg-yellow-200">
                  Renovar
                </button>
              </div>
            ))}
          </div>
        </div>

        {/* Catálogo de Libros */}
        <div>
          <h2 className="text-lg font-semibold mb-4">
            Catálogo de Libros ({filteredLibros.length} libros)
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
            {filteredLibros.map((libro) => (
              <div
                key={libro._id}
                className="bg-white p-4 rounded-lg border border-gray-200 hover:shadow-md transition-shadow"
              >
                <div className="mb-3">
                  <h3 className="font-semibold text-gray-900 text-sm mb-1">
                    {libro.titulo}
                  </h3>
                  <p className="text-xs text-gray-600">por {libro.autor}</p>
                </div>
                <div className="space-y-1 text-xs text-gray-500">
                  <p>ISBN: {libro.isbn}</p>
                  <p>Año: {libro.anio}</p>
                  <p>Editorial: {libro.editorial}</p>
                  <p>Categoría: {libro.categoria}</p>
                </div>
                <div className="mt-3 flex justify-between items-center">
                  <span
                    className={`text-xs px-2 py-1 rounded ${
                      libro.disponible
                        ? "bg-green-100 text-green-800"
                        : "bg-red-100 text-red-800"
                    }`}
                  >
                    {libro.disponible ? "Disponible" : "Prestado"}
                  </span>
                  <button
                    className="text-xs bg-blue-600 text-white px-3 py-1 rounded hover:bg-blue-700 disabled:bg-gray-400"
                    disabled={!libro.disponible}
                  >
                    Solicitar
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};

export default Biblioteca;
