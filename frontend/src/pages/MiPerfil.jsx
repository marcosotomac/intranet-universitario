import React from "react";

const MiPerfil = () => {
  return (
    <div className="space-y-6">
      <div className="card">
        <h1 className="text-2xl font-bold text-gray-900 mb-6">Mi Perfil</h1>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div>
            <h2 className="text-lg font-semibold mb-4">Información Personal</h2>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Nombre
                </label>
                <input
                  type="text"
                  className="input-field mt-1"
                  defaultValue="Juan Pérez"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Email
                </label>
                <input
                  type="email"
                  className="input-field mt-1"
                  defaultValue="juan.perez@universidad.edu.pe"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Teléfono
                </label>
                <input
                  type="tel"
                  className="input-field mt-1"
                  defaultValue="+51 999 123 456"
                />
              </div>
            </div>
          </div>
          <div>
            <h2 className="text-lg font-semibold mb-4">
              Información Académica
            </h2>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Facultad
                </label>
                <input
                  type="text"
                  className="input-field mt-1"
                  defaultValue="Ingeniería"
                  readOnly
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Escuela
                </label>
                <input
                  type="text"
                  className="input-field mt-1"
                  defaultValue="Ingeniería de Sistemas"
                  readOnly
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">
                  Código de Estudiante
                </label>
                <input
                  type="text"
                  className="input-field mt-1"
                  defaultValue="2021120001"
                  readOnly
                />
              </div>
            </div>
          </div>
        </div>
        <div className="mt-6">
          <button className="btn-primary">Actualizar Perfil</button>
        </div>
      </div>
    </div>
  );
};

export default MiPerfil;
