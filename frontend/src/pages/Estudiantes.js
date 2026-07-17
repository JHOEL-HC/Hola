import React, { useEffect, useState } from 'react';
import { estudiantesAPI, handleApiError, showSuccess } from '../services/api';
import Swal from 'sweetalert2';

const Estudiantes = () => {
  const [estudiantes, setEstudiantes] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    cargarEstudiantes();
  }, []);

  const cargarEstudiantes = async () => {
    try {
      const response = await estudiantesAPI.getAll();
      setEstudiantes(response.data);
    } catch (error) {
      handleApiError(error);
    } finally {
      setLoading(false);
    }
  };

  const eliminar = async (id) => {
    const result = await Swal.fire({
      title: '¿Estás seguro?',
      text: 'Esta acción no se puede deshacer',
      icon: 'warning',
      showCancelButton: true,
      confirmButtonColor: '#ef4444',
      cancelButtonColor: '#6b7280',
      confirmButtonText: 'Sí, eliminar',
      cancelButtonText: 'Cancelar'
    });

    if (result.isConfirmed) {
      try {
        await estudiantesAPI.delete(id);
        showSuccess('Estudiante eliminado exitosamente');
        cargarEstudiantes();
      } catch (error) {
        handleApiError(error);
      }
    }
  };

  const descargarPlantilla = async () => {
    try {
      const response = await estudiantesAPI.descargarPlantilla();
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', 'plantilla_estudiantes.xlsx');
      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch (error) {
      handleApiError(error);
    }
  };

  if (loading) {
    return <div className="text-center py-8">Cargando...</div>;
  }

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h2 className="text-2xl font-bold text-gray-800">Gestión de Estudiantes</h2>
        <div className="space-x-2">
          <button
            onClick={descargarPlantilla}
            className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-lg transition"
            data-testid="download-template-button"
          >
            📥 Descargar Plantilla
          </button>
        </div>
      </div>

      <div className="bg-white rounded-xl shadow-md overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full" data-testid="students-table">
            <thead className="bg-gray-50">
              <tr>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">DNI</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Nombres</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Apellidos</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Grado</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Sección</th>
                <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {estudiantes.map((estudiante) => (
                <tr key={estudiante.id_estudiante} className="hover:bg-gray-50">
                  <td className="px-6 py-4 text-sm text-gray-900">{estudiante.dni}</td>
                  <td className="px-6 py-4 text-sm text-gray-900">{estudiante.nombres}</td>
                  <td className="px-6 py-4 text-sm text-gray-900">{estudiante.apellidos}</td>
                  <td className="px-6 py-4 text-sm text-gray-900">{estudiante.numero_grado}</td>
                  <td className="px-6 py-4 text-sm text-gray-900">{estudiante.letra_seccion}</td>
                  <td className="px-6 py-4 text-sm">
                    <button
                      onClick={() => eliminar(estudiante.id_estudiante)}
                      className="text-red-600 hover:text-red-800"
                      data-testid={`delete-student-${estudiante.id_estudiante}`}
                    >
                      🗑️ Eliminar
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default Estudiantes;
