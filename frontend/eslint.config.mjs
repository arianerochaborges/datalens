import ts from 'typescript-eslint';
export default [
 {ignores:['dist/**','.angular/**','node_modules/**']},
 ...ts.configs.recommended,
];
