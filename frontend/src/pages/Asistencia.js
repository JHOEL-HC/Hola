import React, { useEffect, useState } from 'react';
import { asistenciaAPI, asignacionesAPI, handleApiError, showSuccess } from '../services/api';

const Asistencia = () => {
  const [asignaciones, setAsignaciones] = useState([]);
  const [asignacionSeleccionada, setAsignacionSeleccionada] = useState('');
  const [estudiantes, setEstudiantes] = useState([]);
  const [fecha, setFecha] = useState(new Date().toISOString().split('T')[0]);
  const [hora, setHora] = useState(new Date().toTimeString().slice(0,5));

  useEffect(() => {
    cargarAsignaciones();
  }, []);

  const cargarAsignaciones = async () => {
    try {
      const response = await asignacionesAPI.getAll();
      setAsignaciones(response.data);
    } catch (error) {
      handleApiError(error);
    }
  };

  const cargarEstudiantes = async (idAsignacion) => {
    try {
      const response = await asistenciaAPI.getEstudiantesPorAsignacion(idAsignacion);
      setEstudiantes(response.data.map(e => ({ ...e, estado: 'Asistió', observacion: '' })));
    } catch (error) {
      handleApiError(error);
    }
  };

  const handleAsignacionChange = (e) => {
    const id = e.target.value;
    setAsignacionSeleccionada(id);
    if (id) cargarEstudiantes(id);
  };

  const handleEstadoChange = (index, estado) => {
    const nuevosEstudiantes = [...estudiantes];
    nuevosEstudiantes[index].estado = estado;
    setEstudiantes(nuevosEstudiantes);
  };

  const registrarAsistencia = async () => {
    if (!asignacionSeleccionada) {
      handleApiError({ response: { data: { detail: 'Seleccione una asignación' }}});
      return;
    }

    try {
      const datos = {
        fecha,
        hora_inicio: hora,
        id_asignacion: parseInt(asignacionSeleccionada),
        estudiantes: estudiantes.map(e => ({
          id_estudiante: e.id_estudiante,
          estado: e.estado,
          observacion: e.observacion || null
        }))
      };

      await asistenciaAPI.registrar(datos);
      showSuccess('Asistencia registrada exitosamente');
      setEstudiantes([]);
      setAsignacionSeleccionada('');
    } catch (error) {
      handleApiError(error);
    }
  };

  return (
    <div className="space-y-6">
      <h2 className="text-2xl font-bold">Registrar Asistencia</h2>

      <div className="bg-white rounded-xl shadow-md p-6 space-y-4">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium mb-2">Asignación</label>
            <select
              value={asignacionSeleccionada}
              onChange={handleAsignacionChange}
              className="w-full border rounded-lg px-3 py-2"
              data-testid="select-asignacion"
            >
              <option value="">Seleccione...</option>
              {asignaciones.map(a => (
                <option key={a.id_asignacion} value={a.id_asignacion}>
                  {a.nombre_curso} - {a.numero_grado}{a.letra_seccion}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium mb-2">Fecha</label>
            <input
              type="date"
              value={fecha}
              onChange={(e) => setFecha(e.target.value)}
              className="w-full border rounded-lg px-3 py-2"
              data-testid="input-fecha"
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-2">Hora</label>
            <input
              type="time"
              value={hora}
              onChange={(e) => setHora(e.target.value)}
              className="w-full border rounded-lg px-3 py-2"
              data-testid="input-hora"
            />
          </div>
        </div>

        {estudiantes.length > 0 && (
          <>
            <div className="overflow-x-auto mt-6">
              <table className="w-full" data-testid="attendance-table">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-4 py-2 text-left">DNI</th>
                    <th className="px-4 py-2 text-left">Estudiante</th>
                    <th className="px-4 py-2 text-center">Estado</th>
                    <th className="px-4 py-2 text-left">Observación</th>
                  </tr>
                </thead>
                <tbody>
                  {estudiantes.map((estudiante, index) => (
                    <tr key={estudiante.id_estudiante} className="border-t">
                      <td className="px-4 py-2">{estudiante.dni}</td>
                      <td className="px-4 py-2">{estudiante.nombres} {estudiante.apellidos}</td>
                      <td className="px-4 py-2">
                        <select
                          value={estudiante.estado}
                          onChange={(e) => handleEstadoChange(index, e.target.value)}
                          className="border rounded px-2 py-1 text-sm"
                          data-testid={`select-estado-${estudiante.id_estudiante}`}
                        >
                          <option value="Asistió">✅ Asistió</option>
                          <option value="Tardanza">⏰ Tardanza</option>
                          <option value="Falta">❌ Falta</option>
                          <option value="Justificado">📝 Justificado</option>
                        </select>
                      </td>
                      <td className="px-4 py-2">
                        <input
                          type="text"
                          value={estudiante.observacion}
                          onChange={(e) => {
                            const nuevos = [...estudiantes];
                            nuevos[index].observacion = e.target.value;
                            setEstudiantes(nuevos);
                          }}
                          className="border rounded px-2 py-1 text-sm w-full"
                          placeholder="Observación opcional"
                        />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <button
              onClick={registrarAsistencia}
              className="w-full bg-blue-600 hover:bg-blue-700 text-white py-3 rounded-lg font-semibold mt-4"
              data-testid="submit-attendance-button"
            >
              💾 Registrar Asistencia
            </button>
          </>
        )}
      </div>
    </div>
  );
};

export default Asistencia;
