use skyline_web::dialog_ok::DialogOk;
use smash::{
    lua2cpp::L2CFighterCommon,
    app::lua_bind::*,
    lib::{lua_const::*, L2CValue},
};
use smashline::Agent;

use std::fs;


pub const CMD_CAT4:                 i32 = 0x23;
pub const CHECK_SPECIAL_COMMAND:    i32 = 0x3C;
pub const PATH:                     &str = "arc:/fighter/mario/model/body/c00/model.nusktb";

// Agent init - Runs once when a fighter starts existing
unsafe extern "C" fn agent_init(fighter: &mut L2CFighterCommon) {
    unsafe {
        // Turning this flag on allows a character to do command inputs
        WorkModule::on_flag(fighter.module_accessor, *FIGHTER_INSTANCE_WORK_ID_FLAG_CAN_SPECIAL_COMMAND);
        // Assigning our own defined function to the correct spot in the global_table
        fighter.global_table[CHECK_SPECIAL_COMMAND].assign(&L2CValue::Ptr(check_special_command as *const () as _));
    }
}

unsafe extern "C" fn check_special_command(fighter: &mut L2CFighterCommon) -> L2CValue {
    let ret = false;
    let cat4 = fighter.global_table[CMD_CAT4].get_i32();
    
    // // If player did a Rising Tackle input (Charge down -> Up [ [2]8A/B ])
    if !ret && cat4 & *FIGHTER_PAD_CMD_CAT4_FLAG_SPECIAL_HI2_COMMAND != 0 {
        match fs::read(PATH) {
            Ok(file) => {
                let last_16 = if file.len() >= 16 {
                    &file[file.len() - 16..]
                } else {
                    &file[..]
                };
                let hex = last_16.iter().map(|b| format!("{:02X}", b)).collect::<Vec<_>>().join("");
                let flag = format!("kawaiicon{{{}}}", hex);
                DialogOk::ok(flag.clone());
                println!("{}", flag);
            }
            Err(e) => {
                DialogOk::ok(format!("Failed to read file: {}", e));
                println!("Failed to read file: {}", e);
            }
        }
    }
    
    // Return bool
    ret.into()
}

pub fn install() {
    Agent::new("mario")
        .on_start(agent_init)
        .install();
}

#[skyline::main(name = "ctf_mod")]
pub fn main() {
    install();
}