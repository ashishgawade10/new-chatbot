/* Requests browser geolocation only after the user explicitly clicks "Use my location". */

const LocationModule = (() => {
  function requestLocation() {
    return new Promise((resolve, reject) => {
      if (!("geolocation" in navigator)) {
        reject(new Error("Location access is disabled. You can search by terminal, gate, or location instead."));
        return;
      }
      navigator.geolocation.getCurrentPosition(
        (pos) => resolve({ latitude: pos.coords.latitude, longitude: pos.coords.longitude }),
        () => reject(new Error("Location access is disabled. You can search by terminal, gate, or location instead.")),
        { timeout: 8000 }
      );
    });
  }

  return { requestLocation };
})();
