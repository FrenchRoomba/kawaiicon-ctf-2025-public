import { DatabaseSync } from 'node:sqlite';

// Table seed data
const USERS = [
    {username: "hexf", balance: 1000},
    {username: "ss23", balance: 1000},
    {username: "jamie", balance: 1000},
    {username: "tomais", balance: 1000}
];

const SHARES = [
    {__owner_id: "hexf", stock: "OXF", amount: 1000},
    {__owner_id: "hexf", stock: "FRR", amount: 1000},
    {__owner_id: "ss23", stock: "FRR", amount: 1000},
    {__owner_id: "jamie", stock: "FRR", amount: 1000},
    {__owner_id: "tomais", stock: "FRR", amount: 1000},
];

export class Database {
    constructor(path) {
        this.db = new DatabaseSync(path);
    }

    create_tables() {
        this.db.exec(`
            CREATE TABLE users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                password TEXT DEFAULT (HEX(RANDOMBLOB(32))),
                balance INTEGER DEFAULT 10000 CHECK (balance >= 0)
            );
        `);

        this.db.exec(`
            CREATE TABLE shares (
                owner_id INTEGER NOT NULL,
                stock CHAR(3) NOT NULL,
                amount INTEGER DEFAULT 1 CHECK (amount >= 0),
                UNIQUE(owner_id, stock)
            );
        `);    

        this.db.exec(`
            CREATE TABLE orders (
                order_id INTEGER PRIMARY KEY AUTOINCREMENT,
                seller_id INTEGER NOT NULL,
                stock CHAR(3) NOT NULL,
                stock_amount INTEGER DEFAULT 1,
                price INTEGER DEFAULT 0
            );
        `)

        this.db.exec(`
            CREATE TABLE minutes (
                stock CHAR(3) NOT NULL,
                date TEXT NOT NULL,
                transcript TEXT NOT NULL
            );
        `)
    }


    prepare(statement) {
        return this.db.prepare(statement)
    }

    seed_table(table_name, data){
        for(const row of data){
            const cols_raw = Object.keys(row);
            const cols = cols_raw.map(col => col.replace("__",""));
            const col_qmks = cols.map(_=>"?");

            for(const col of cols_raw) {
                if(col.startsWith("__")) {
                    if(col == "__owner_id") {
                        const {user_id} = this.prepare(
                            "SELECT user_id FROM users WHERE username = ? LIMIT 1")
                            .get(row[col]);
                        row["owner_id"] = user_id;
                    }
                }
            }

            const stmt = this.prepare(
                `INSERT INTO ${table_name} (${cols.join()})
                    VALUES (${col_qmks.join()})`);
            
            const row_data = cols.map(col => row[col]);
            
            stmt.run.apply(stmt, row_data)
        }
    }

    seed() {
        this.create_tables()

        this.seed_table("users", USERS)
        this.seed_table("shares", SHARES)
    }
}


export const db = new Database(":memory:");