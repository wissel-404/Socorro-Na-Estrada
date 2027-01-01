import { useCallback, useEffect, useState } from 'react';
import * as Location from 'expo-location';

export type Coordinates = { latitude: number; longitude: number };
type LocationState = { status: 'loading' | 'ready' | 'denied' | 'unavailable'; address: string; coordinates?: Coordinates };

export function useCurrentLocation() {
  const [state, setState] = useState<LocationState>({ status: 'loading', address: 'A obter localização…' });
  const refresh = useCallback(async () => {
    setState({ status: 'loading', address: 'A obter localização…' });
    try {
      const permission = await Location.requestForegroundPermissionsAsync();
      if (permission.status !== 'granted') {
        setState({ status: 'denied', address: 'Permissão de localização não concedida' });
        return;
      }
      const position = await Location.getCurrentPositionAsync({ accuracy: Location.Accuracy.Balanced });
      const coordinates = { latitude: position.coords.latitude, longitude: position.coords.longitude };
      let address = `${coordinates.latitude.toFixed(5)}, ${coordinates.longitude.toFixed(5)}`;
      try {
        const results = await Location.reverseGeocodeAsync(coordinates);
        const place = results[0];
        if (place) address = [place.street, place.name, place.district, place.city, place.region].filter(Boolean).filter((part, index, all) => all.indexOf(part) === index).join(', ') || address;
      } catch { /* Coordinates remain useful if reverse geocoding is unavailable. */ }
      setState({ status: 'ready', address, coordinates });
    } catch {
      setState({ status: 'unavailable', address: 'Localização indisponível' });
    }
  }, []);
  useEffect(() => { void refresh(); }, [refresh]);
  return { ...state, refresh };
}
