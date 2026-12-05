import Database from "better-sqlite3";

// Kho luat chi doc: moi thay doi du lieu deu di qua notebook xuat lai tep CSDL
export function openDatabase(dbPath) {
  return new Database(dbPath, { readonly: true, fileMustExist: true });
}
