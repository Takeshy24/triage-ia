-- ═══════════════════════════════════════════════
-- DATOS DE PRUEBA - SISTEMA DE TRIAJE
-- ═══════════════════════════════════════════════

-- Insertar más usuarios de prueba
INSERT INTO usuarios (username, password_hash, rol, email) VALUES
('dr_martinez', crypt('medico123', gen_salt('bf')), 'medico', 'dr.martinez@clinica.com'),
('enf_perez', crypt('medico123', gen_salt('bf')), 'enfermero', 'enf.perez@clinica.com'),
('admin_sistema', crypt('admin123', gen_salt('bf')), 'administrador', 'sistemas@clinica.com');

-- Insertar pacientes de prueba
INSERT INTO pacientes (nombre, fecha_nacimiento, genero, contacto, antecedentes, id_hce_externo) VALUES
('Ana María García López', '1985-03-15', 'Femenino', '+56 9 1234 5678', 'Diabetes tipo 2 diagnosticada 2018. Hipertensión arterial 2019. Apendicectomía 2020. Alergia a penicilina.', 'HCE-001'),
('Carlos Alberto Ruiz Martínez', '1970-11-22', 'Masculino', '+56 9 8765 4321', 'Infarto agudo al miocardio 2021. Stent coronario 2021. Hipercolesterolemia.', 'HCE-002'),
('María José Torres Silva', '1992-07-08', 'Femenino', '+56 9 2468 1357', 'Asma bronquial desde infancia. Rinitis alérgica. Sin cirugías previas.', 'HCE-003'),
('Juan Pablo Rodríguez Díaz', '1965-01-30', 'Masculino', '+56 9 9876 5432', 'EPOC diagnosticado 2015. Ex fumador (30 años). HTA controlada.', 'HCE-004'),
('Laura Valentina Morales Castro', '2000-09-14', 'Femenino', '+56 9 5555 7777', 'Sin antecedentes mórbidos. Alergia a sulfa. Amigdalectomía 2010.', 'HCE-005'),
('Pedro Ignacio Soto Vargas', '1958-05-20', 'Masculino', '+56 9 3333 4444', 'Diabetes tipo 2 insulinodependiente. Neuropatía diabética. Insuficiencia renal crónica etapa 3.', 'HCE-006'),
('Carmen Gloria Muñoz Rojas', '1978-12-03', 'Femenino', '+56 9 1111 2222', 'Hipotiroidismo. Depresión mayor controlada. Cesárea 2015.', 'HCE-007'),
('Francisco Javier León Pardo', '1995-04-18', 'Masculino', '+56 9 6666 8888', 'Sin antecedentes. Deportista. Fractura de tobillo 2019.', 'HCE-008');

-- Insertar triajes de ejemplo (últimos 7 días)
INSERT INTO triajes (id_paciente, id_usuario, presion_sistolica, presion_diastolica, frecuencia_cardiaca, temperatura, saturacion_o2, sintomas, nivel_urgencia, recomendaciones, estado, enviado_hce, created_at) VALUES
-- Día actual (crítico)
(1, 2, 190, 110, 115, 37.8, 93, 'Dolor torácico opresivo de 2 horas de evolución, irradiado a brazo izquierdo. Diaforesis profusa. Náuseas.', 'critico', 'Activación inmediata de código IAM. ECG urgente. Monitoreo cardíaco continuo. Preparar acceso venoso.', 'completado', true, NOW() - INTERVAL '2 hours'),
(2, 2, 145, 95, 98, 38.1, 95, 'Dificultad respiratoria moderada. Tos con expectoración verdosa. Fiebre de 3 días.', 'alto', 'Radiografía de tórax. Gasometría arterial. Iniciar oxigenoterapia si SatO2 < 94%.', 'completado', true, NOW() - INTERVAL '3 hours'),
(3, 3, 120, 80, 72, 36.5, 99, 'Control de rutina. Refiere cansancio general. Sin síntomas agudos.', 'bajo', 'Control ambulatorio. Solicitar exámenes de rutina. Reevaluar en 1 semana.', 'completado', false, NOW() - INTERVAL '4 hours'),

-- Ayer
(4, 1, 160, 100, 88, 37.2, 94, 'Exacerbación de EPOC. Aumento de disnea habitual. Uso de musculatura accesoria.', 'alto', 'Broncodilatadores nebulizados. Corticoides sistémicos. Evaluar hospitalización.', 'completado', true, NOW() - INTERVAL '1 day'),
(5, 1, 110, 70, 95, 39.2, 97, 'Fiebre alta súbita. Dolor abdominal difuso. Vómitos en 3 ocasiones.', 'moderado', 'Hidratación endovenosa. Antipiréticos. Ecografía abdominal. Hemograma urgente.', 'completado', true, NOW() - INTERVAL '1 day'),
(6, 2, 150, 90, 82, 36.8, 96, 'Mareos frecuentes. Visión borrosa. Parestesias en miembros inferiores.', 'moderado', 'Control glicémico. Evaluación neurológica. Ajuste de insulinoterapia.', 'en_progreso', false, NOW() - INTERVAL '1 day'),

-- Hace 2 días
(7, 3, 115, 75, 68, 36.4, 98, 'Cuadro depresivo. Insomnio de 2 semanas. Pérdida de apetito.', 'bajo', 'Evaluación por psiquiatría. Iniciar ISRS. Control en 2 semanas.', 'completado', false, NOW() - INTERVAL '2 days'),
(8, 1, 130, 85, 110, 37.0, 96, 'Dolor torácico punzante post ejercicio. Palpitaciones. Mareo.', 'alto', 'ECG urgente. Enzimas cardíacas. Holter de arritmias. Reposo deportivo.', 'completado', true, NOW() - INTERVAL '2 days'),

-- Hace 3 días
(1, 2, 155, 95, 78, 36.9, 95, 'Control de diabetes. Glicemia alterada. Polidipsia y poliuria.', 'moderado', 'Ajustar metformina. Hemoglobina glicosilada. Control nefrológico.', 'completado', true, NOW() - INTERVAL '3 days'),
(3, 3, 118, 78, 74, 36.6, 99, 'Crisis asmática leve. Sibilancias audibles. Tos seca.', 'moderado', 'Salbutamol inhalado. Control ambiental. Espirometría de control.', 'completado', false, NOW() - INTERVAL '3 days'),

-- Hace 5 días
(5, 1, 125, 82, 70, 36.3, 100, 'Revisión post tratamiento. Evolución favorable. Sin molestias.', 'bajo', 'Alta médica. Continuar tratamiento actual. Control en 1 mes.', 'completado', false, NOW() - INTERVAL '5 days'),
(6, 2, 175, 105, 92, 37.5, 91, 'Crisis hipertensiva. Cefalea intensa. Epistaxis leve. Visión borrosa.', 'critico', 'Labetalol IV. Monitorización en UCI. TAC cerebral. Fondo de ojo urgente.', 'completado', true, NOW() - INTERVAL '5 days'),

-- Hace 7 días
(7, 3, 112, 72, 66, 36.2, 99, 'Control tiroideo. Refiere fatiga y aumento de peso.', 'bajo', 'Ajustar levotiroxina. Perfil tiroideo completo. Control en 3 meses.', 'completado', false, NOW() - INTERVAL '7 days'),
(2, 1, 135, 88, 76, 36.7, 97, 'Dolor precordial atípico. Ansiedad. Antecedentes cardíacos.', 'moderado', 'ECG seriado. Troponinas. Prueba de esfuerzo programada.', 'completado', true, NOW() - INTERVAL '7 days');

-- Insertar resultados de IA para los triajes
INSERT INTO resultados_ia (id_triaje, nivel_urgencia_sugerido, diagnosticos_diferenciales, recomendaciones, confianza_modelo, modelo_utilizado, tiempo_respuesta_ms) VALUES
(1, 'critico', 'Infarto agudo de miocardio con elevación ST, Disección aórtica, Tromboembolismo pulmonar masivo', 'Código IAM inmediato. ECG en menos de 10 minutos. Monitoreo cardíaco continuo.', 0.96, 'gpt-4', 1200),
(2, 'alto', 'Neumonía adquirida en la comunidad, Exacerbación de EPOC, Bronquitis aguda bacteriana', 'Radiografía de tórax. Hemograma y PCR. Inicio de antibioticoterapia empírica.', 0.92, 'gpt-4', 1150),
(3, 'bajo', 'Fatiga crónica, Anemia ferropénica, Hipotiroidismo subclínico', 'Hemograma completo. Perfil tiroideo. Ferritina sérica.', 0.88, 'gpt-4', 980),
(4, 'alto', 'Exacerbación severa de EPOC, Insuficiencia respiratoria aguda, Neumotórax', 'Gasometría arterial urgente. Radiografía de tórax. Evaluar VMNI.', 0.94, 'gpt-4', 1300),
(5, 'moderado', 'Apendicitis aguda, Gastroenteritis bacteriana, Infección urinaria complicada', 'Ecografía abdominal urgente. Hemograma. Hidratación EV.', 0.85, 'gpt-4', 1100);

-- Insertar logs de auditoría de ejemplo
INSERT INTO logs_auditoria (id_usuario, accion, detalles, ip_address, created_at) VALUES
(1, 'LOGIN', 'Inicio de sesión exitoso', '192.168.1.100', NOW() - INTERVAL '2 hours'),
(2, 'CREAR_TRIAJE', 'Triaje creado para paciente Ana María García (ID:1)', '192.168.1.101', NOW() - INTERVAL '2 hours'),
(1, 'CONSULTAR_DASHBOARD', 'Dashboard operacional consultado', '192.168.1.100', NOW() - INTERVAL '1 hour'),
(3, 'ACTUALIZAR_TRIAJE', 'Triaje #4 actualizado a completado', '192.168.1.102', NOW() - INTERVAL '30 minutes'),
(2, 'EXPORTAR_REPORTE', 'Reporte diario exportado en PDF', '192.168.1.101', NOW() - INTERVAL '15 minutes'),
(1, 'SINCRONIZACION_HCE', 'Datos sincronizados con HCE externa', '192.168.1.100', NOW() - INTERVAL '10 minutes');