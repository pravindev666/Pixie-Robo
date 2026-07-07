/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import { Spring } from './types';

export function createSpring(initialValue: number, stiffness = 120, damping = 14): Spring {
  return {
    current: initialValue,
    target: initialValue,
    velocity: 0,
    stiffness,
    damping,
  };
}

export function updateSpring(spring: Spring, deltaTimeSec: number): number {
  const force = (spring.target - spring.current) * spring.stiffness;
  const dampingForce = -spring.velocity * spring.damping;
  const acceleration = force + dampingForce;
  
  spring.velocity += acceleration * deltaTimeSec;
  spring.current += spring.velocity * deltaTimeSec;
  
  return spring.current;
}

export function lerp(start: number, end: number, amt: number): number {
  return (1 - amt) * start + amt * end;
}
