import React, { useEffect, useState } from 'react';
import { asistenciaAPI, handleApiError } from '../services/api';

const Historial = () => {
  const [historial, setHistorial] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    cargarHistorial();
  }, []);

  const cargarHistorial = async () => {
    try {
      const response = await asistenciaAPI.getHistorial({});
      setHistorial(response.data);
    } catch (error) {
      handleApiError(error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) return <div className="text-center py-8">Cargando...</div>;

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Historial de Asistencia</h2>
      <div className="bg-white rounded-xl shadow-md overflow-hidden">
        <table className="w-full" data-testid="history-table">
          <thead className="bg-gray-50">
            <tr>
              <th className="px-4 py-2 text-left">Fecha</th>
              <th className="px-4 py-2 text-left">Curso</th>
              <th className="px-4 py-2 text-left">Estudiante</th>
              <th className="px-4 py-2 text-center">Estado</th>
            </tr>
          </thead>
          <tbody>
            {historial.map((item, i) => (
              <tr key={i} className="border-t hover:bg-gray-50">
                <td className="px-4 py-2">{item.fecha}</td>
                <td className="px-4 py-2">{item.nombre_curso}</td>
                <td className="px-4 py-2">{item.nombres} {item.apellidos}</td>
                <td className="px-4 py-2 text-center">
                  <span className={`px-2 py-1 rounded text-sm ${
                    item.estado === 'Asistió' ? 'bg-green-100 text-green-800' :
                    item.estado === 'Tardanza' ? 'bg-yellow-100 text-yellow-800' :
                    item.estado === 'Falta' ? 'bg-red-100 text-red-800' :
                    'bg-blue-100 text-blue-800'
                  }`}>
                    {item.estado}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default Historial;
