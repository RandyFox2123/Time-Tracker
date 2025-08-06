
function actualizarReloj() {
    const ahora = new Date();

    // Obtener horas en formato de 12 horas
    let horas = ahora.getHours();
    const amPm = horas >= 12 ? 'PM' : 'AM';

    // Convertir a formato de 12 horas
    horas = horas % 12;
    horas = horas ? horas : 12; // la hora 0 es 12 en formato de 12 horas

    const minutos = String(ahora.getMinutes()).padStart(2, '0');
    const segundos = String(ahora.getSeconds()).padStart(2, '0');

    const horaFormateada = `${String(horas).padStart(2, '0')}:${minutos}:${segundos} ${amPm}`;

    const elementoReloj = document.getElementById('reloj_digital');
    if (elementoReloj) {
        elementoReloj.textContent = horaFormateada;
    }
}

// Actualizar cada segundo
actualizarReloj();
setInterval(actualizarReloj, 1000);