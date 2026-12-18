import { Routes } from '@angular/router';
import { Component } from '@angular/core';
@Component({ template: '' })
class View {}
export const routes: Routes = [
  '',
  'data',
  'profile',
  'explore',
  'audit',
  'clean',
  'anomalies',
  'history',
  'report',
].map((path) => ({ path, component: View }));
routes.push({ path: '**', redirectTo: '' });
