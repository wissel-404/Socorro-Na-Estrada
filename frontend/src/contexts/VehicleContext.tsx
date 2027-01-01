import React, { createContext, useContext, useState, type PropsWithChildren } from 'react';

export type CustomerVehicle = { make: string; model: string; plate: string; year: string; color: string; kind: string; fuel: string };

const initialVehicles: CustomerVehicle[] = [
  { make: 'Toyota', model: 'RAV4', plate: 'LD-42-83-HZ', year: '2018', color: 'Cinzento', kind: 'Ligeiro', fuel: 'Gasolina' },
];

type VehicleContextValue = {
  vehicles: CustomerVehicle[];
  addVehicle: (vehicle: CustomerVehicle) => void;
  updateVehicle: (index: number, vehicle: CustomerVehicle) => void;
  removeVehicle: (index: number) => void;
};

const VehicleContext = createContext<VehicleContextValue | undefined>(undefined);

export function VehicleProvider({ children }: PropsWithChildren) {
  const [vehicles, setVehicles] = useState(initialVehicles);
  const addVehicle = (vehicle: CustomerVehicle) => setVehicles((current) => [...current, vehicle]);
  const updateVehicle = (index: number, vehicle: CustomerVehicle) => setVehicles((current) => current.map((item, itemIndex) => itemIndex === index ? vehicle : item));
  const removeVehicle = (index: number) => setVehicles((current) => current.length > 1 ? current.filter((_, itemIndex) => itemIndex !== index) : current);
  return <VehicleContext.Provider value={{ vehicles, addVehicle, updateVehicle, removeVehicle }}>{children}</VehicleContext.Provider>;
}

export function useVehicles(): VehicleContextValue {
  const context = useContext(VehicleContext);
  if (!context) throw new Error('useVehicles must be used within VehicleProvider');
  return context;
}
