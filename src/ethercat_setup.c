/*
 * EtherCAT setup for the WAGO 750-354.
 *
 * This file owns the master, the PDO description, and the offsets.
 * wago_io.c calls it once per millisecond. Python never includes it
 * and never learns an offset.
 *
 * The PDO tables below are a snapshot from `sudo ethercat cstruct -p 0`.
 * Regenerate them if a module is added or moved on the rail.
 *
 * domain_regs is the list of terminals this program can write. An entry
 * that is in the PDO tables but missing here has no address, so the
 * coupler will not see it. out[0] writes 0x7000:01. out[7] writes
 * 0x7000:08. On this module that is not letter order:
 *
 *   01=A  02=E  03=B  04=F  05=C  06=G  07=D  08=H
 *
 * funct.OUTPUTS must use that same order, or do1_b will move terminal E.
 */

#include "ethercat_setup.h"
#include "config.h"

#include <stdio.h>
#include <ecrt.h>

static ec_master_t       *master = NULL;
static ec_domain_t       *domain = NULL;
static ec_slave_config_t *sc     = NULL;
static uint8_t           *domain_pd = NULL;

/* Filled in by ecrt_domain_reg_pdo_entry_list. Index 0 is subindex 01. */
static unsigned int do_offset[DO_COUNT];
static unsigned int do_bit[DO_COUNT];

/*
 * One row per PDO entry the coupler published.
 * index, subindex, bit length.
 * 0x0000 rows are padding the coupler inserted. Do not delete them.
 */
static const ec_pdo_entry_info_t slave_0_pdo_entries[] = {
    /* 0x16ff, coupler status bits. Not written by this program. */
    {0xf200, 0x01, 1},
    {0xf200, 0x02, 1},
    {0xf200, 0x03, 1},
    {0xf200, 0x04, 1},
    {0x0000, 0x00, 12},
    {0xf200, 0x05, 16},

    /* 0x1600, the 8-output module. Subindex 01 through 08. */
    {0x7000, 0x01, 1},
    {0x7000, 0x02, 1},
    {0x7000, 0x03, 1},
    {0x7000, 0x04, 1},
    {0x7000, 0x05, 1},
    {0x7000, 0x06, 1},
    {0x7000, 0x07, 1},
    {0x7000, 0x08, 1},

    {0x0000, 0x00, 8},

    /* 0x1aff, coupler inputs. Not read by this program yet. */
    {0xf100, 0x01, 1},
    {0xf100, 0x02, 1},
    {0xf100, 0x03, 1},
    {0xf100, 0x04, 1},
    {0x0000, 0x00, 11},
    {0x10f3, 0x04, 1},
    {0xf100, 0x05, 16},
};

/*
 * PDOs group the entries above. The third field is the entry count.
 * The fourth field points into slave_0_pdo_entries.
 * 0x1600 starts at entry 6, which is 0x7000:01, and takes the next 8.
 */
static const ec_pdo_info_t slave_0_pdos[] = {
    {0x16ff, 6, slave_0_pdo_entries + 0},
    {0x1600, 8, slave_0_pdo_entries + 6},
    {0x1701, 1, slave_0_pdo_entries + 14},
    {0x1aff, 7, slave_0_pdo_entries + 15},
};

/*
 * Sync managers. SM2 is the output direction and carries the three
 * output PDOs. SM3 is the input direction. The watchdog is enabled on
 * SM2, so the coupler drops the outputs if this process stops cycling.
 */
static const ec_sync_info_t slave_0_syncs[] = {
    {0, EC_DIR_OUTPUT, 0, NULL, EC_WD_DISABLE},
    {1, EC_DIR_INPUT,  0, NULL, EC_WD_DISABLE},
    {2, EC_DIR_OUTPUT, 3, slave_0_pdos + 0, EC_WD_ENABLE},
    {3, EC_DIR_INPUT,  1, slave_0_pdos + 3, EC_WD_DISABLE},
    {0xff}
};

/*
 * Terminals this program wants an address for. Order is subindex order.
 * do_offset[i] receives the byte offset of 0x7000:(i+1). do_bit[i]
 * receives the bit within that byte. wago_io writes out[i] there.
 */
static const ec_pdo_entry_reg_t domain_regs[] = {
    {SLAVE_ALIAS, SLAVE_POSITION, VENDOR_ID, PRODUCT_CODE, 0x7000, 0x01, &do_offset[0], &do_bit[0]},
    {SLAVE_ALIAS, SLAVE_POSITION, VENDOR_ID, PRODUCT_CODE, 0x7000, 0x02, &do_offset[1], &do_bit[1]},
    {SLAVE_ALIAS, SLAVE_POSITION, VENDOR_ID, PRODUCT_CODE, 0x7000, 0x03, &do_offset[2], &do_bit[2]},
    {SLAVE_ALIAS, SLAVE_POSITION, VENDOR_ID, PRODUCT_CODE, 0x7000, 0x04, &do_offset[3], &do_bit[3]},
    {SLAVE_ALIAS, SLAVE_POSITION, VENDOR_ID, PRODUCT_CODE, 0x7000, 0x05, &do_offset[4], &do_bit[4]},
    {SLAVE_ALIAS, SLAVE_POSITION, VENDOR_ID, PRODUCT_CODE, 0x7000, 0x06, &do_offset[5], &do_bit[5]},
    {SLAVE_ALIAS, SLAVE_POSITION, VENDOR_ID, PRODUCT_CODE, 0x7000, 0x07, &do_offset[6], &do_bit[6]},
    {SLAVE_ALIAS, SLAVE_POSITION, VENDOR_ID, PRODUCT_CODE, 0x7000, 0x08, &do_offset[7], &do_bit[7]},
    {}
};

int ethercat_init(void)
{
    /*
     * Request the master, describe the coupler, register the eight
     * outputs, and activate. Any failure returns -1. wago_io exits.
     * Offsets are not valid until ecrt_domain_reg_pdo_entry_list returns.
     */
    printf("Requesting EtherCAT master...\n");
    master = ecrt_request_master(MASTER_INDEX);
    if (!master) {
        fprintf(stderr, "ERROR: Failed to request master\n");
        return -1;
    }

    domain = ecrt_master_create_domain(master);
    if (!domain) {
        fprintf(stderr, "ERROR: Failed to create domain\n");
        return -1;
    }

    printf("Configuring WAGO 750-354...\n");
    sc = ecrt_master_slave_config(master, SLAVE_ALIAS, SLAVE_POSITION,
                                  VENDOR_ID, PRODUCT_CODE);
    if (!sc) {
        fprintf(stderr, "ERROR: Failed to get slave configuration\n");
        return -1;
    }

    if (ecrt_slave_config_pdos(sc, EC_END, slave_0_syncs)) {
        fprintf(stderr, "ERROR: Failed to configure PDOs\n");
        return -1;
    }

    if (ecrt_domain_reg_pdo_entry_list(domain, domain_regs)) {
        fprintf(stderr, "ERROR: Failed to register PDO entries\n");
        return -1;
    }

    printf("Activating master...\n");
    if (ecrt_master_activate(master)) {
        fprintf(stderr, "ERROR: Failed to activate master\n");
        return -1;
    }

    domain_pd = ecrt_domain_data(domain);
    if (!domain_pd) {
        fprintf(stderr, "ERROR: Failed to get domain process data\n");
        return -1;
    }

    printf("EtherCAT ready. 01=A 02=E 03=B 04=F 05=C 06=G 07=D 08=H\n");
    for (int i = 0; i < DO_COUNT; i++) {
        printf("  out[%d]  0x7000:%02d  offset=%u bit=%u\n",
               i, i + 1, do_offset[i], do_bit[i]);
    }
    return 0;
}

void ethercat_shutdown(void)
{
    /* Release the master. Safe to call if init failed partway through. */
    if (master) {
        ecrt_release_master(master);
        master = NULL;
    }
}

void ethercat_receive_process(void)
{
    /* Pull the latest frame and decode it into domain_pd. */
    ecrt_master_receive(master);
    ecrt_domain_process(domain);
}

void ethercat_queue_send(void)
{
    /* Queue domain_pd and send the frame. Call after the outputs are written. */
    ecrt_domain_queue(domain);
    ecrt_master_send(master);
}

uint8_t *ethercat_domain_pd(void)
{
    return domain_pd;
}

unsigned int ethercat_do_offset(int index)
{
    return do_offset[index];
}

unsigned int ethercat_do_bit(int index)
{
    return do_bit[index];
}

void ethercat_write_outputs(const uint8_t *bits)
{
    /*
     * Write out[0] through out[7] to subindex 01 through 08.
     * bits[i] is 0 or 1. The caller decides which terminals are on.
     * This function does not know actuator names.
     */
    for (int i = 0; i < DO_COUNT; i++) {
        EC_WRITE_BIT(domain_pd + do_offset[i], do_bit[i], bits[i] ? 1 : 0);
    }
}