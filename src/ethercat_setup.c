/*
 * EtherCAT setup for the WAGO 750-354 plus the 750-430.
 *
 * This file owns the master, the PDO description, and the offsets.
 * wago_io.c calls it once per millisecond. Python never includes it
 * and never learns an offset.
 *
 * The PDO tables below are a snapshot from `sudo ethercat cstruct -p 0`.
 * Regenerate them if a module is added or moved on the rail.
 *
 * domain_regs is the list of output terminals this program can write.
 * di_regs is the list of input terminals this program can read.
 * An entry that is in the PDO tables but missing from these lists has
 * no address, so the program cannot see it.
 *
 * out[0] writes 0x7000:01. out[7] writes 0x7000:08. On the output
 * module that is not letter order:
 *
 *   01=A  02=E  03=B  04=F  05=C  06=G  07=D  08=H
 *
 * di_raw[0] reads 0x6010:01. di_raw[7] reads 0x6010:08. funct.INPUTS
 * must use that same order, or di1_b will report the wrong terminal.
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
static unsigned int di_offset[DI_COUNT];
static unsigned int di_bit[DI_COUNT];
static unsigned int enc_ctrl_offset;
static unsigned int enc_ctrl_bit;
static unsigned int enc_set_val_offset;
static unsigned int enc_set_val_bit;
static unsigned int enc_status_offset;
static unsigned int enc_status_bit;
static unsigned int enc_count_offset;
static unsigned int enc_count_bit;

/*
 * One row per PDO entry the coupler published.
 * index, subindex, bit length.
 * 0x0000 rows are padding the coupler inserted. Do not delete them.
 */
static const ec_pdo_entry_info_t slave_0_pdo_entries[] = {
    {0xf200, 0x01, 1}, /* K-Bus Cycle Overrun Flag Disable */
    {0xf200, 0x02, 1}, /* Input Process Data Hold Request */
    {0xf200, 0x03, 1}, /* Output Process Data Hold Request */
    {0xf200, 0x04, 1}, /* Output Process Data Clear Request */
    {0x0000, 0x00, 12}, /* Gap */
    {0xf200, 0x05, 16}, /* Diagnostics Control Word */
    {0x7020, 0x01, 8}, /* Channel 1, Control */
    {0x0000, 0x00, 8}, /* Gap */
    {0x7020, 0x02, 16}, /* Channel 1, Word 1 */
    {0x7020, 0x03, 8}, /* Channel 2, Control */
    {0x0000, 0x00, 8}, /* Gap */
    {0x7020, 0x04, 16}, /* Channel 2, Word 1 */
    {0x7000, 0x01, 1}, /* Channel 1, Data 1 */
    {0x7000, 0x02, 1}, /* Channel 2, Data 1 */
    {0x7000, 0x03, 1}, /* Channel 3, Data 1 */
    {0x7000, 0x04, 1}, /* Channel 4, Data 1 */
    {0x7000, 0x05, 1}, /* Channel 5, Data 1 */
    {0x7000, 0x06, 1}, /* Channel 6, Data 1 */
    {0x7000, 0x07, 1}, /* Channel 7, Data 1 */
    {0x7000, 0x08, 1}, /* Channel 8, Data 1 */
    {0x0000, 0x00, 8}, /* Gap */
    {0xf100, 0x01, 1}, /* K-Bus Cycle Overrun Flag */
    {0xf100, 0x02, 1}, /* Input Process Data Hold Ack. */
    {0xf100, 0x03, 1}, /* Output Process Data Hold Ack. */
    {0xf100, 0x04, 1}, /* Output Process Data Clear Ack. */
    {0x0000, 0x00, 11}, /* Gap */
    {0x10f3, 0x04, 1}, /* New Message Available */
    {0xf100, 0x05, 16}, /* Diagnostics Status Word */
    {0x6020, 0x01, 8}, /* Channel 1, Status */
    {0x0000, 0x00, 8}, /* Gap */
    {0x6020, 0x02, 16}, /* Channel 1, Word 1 */
    {0x6020, 0x03, 8}, /* Channel 2, Status */
    {0x0000, 0x00, 8}, /* Gap */
    {0x6020, 0x04, 16}, /* Channel 2, Word 1 */
    {0x6010, 0x01, 1}, /* Channel 1, Data 1 */
    {0x6010, 0x02, 1}, /* Channel 2, Data 1 */
    {0x6010, 0x03, 1}, /* Channel 3, Data 1 */
    {0x6010, 0x04, 1}, /* Channel 4, Data 1 */
    {0x6010, 0x05, 1}, /* Channel 5, Data 1 */
    {0x6010, 0x06, 1}, /* Channel 6, Data 1 */
    {0x6010, 0x07, 1}, /* Channel 7, Data 1 */
    {0x6010, 0x08, 1}, /* Channel 8, Data 1 */
    {0x0000, 0x00, 8}, /* Gap */
};

/*
 * PDOs group the entries above. The third field is the entry count.
 * The fourth field points into slave_0_pdo_entries.
 * 0x1600 starts at entry 6, which is 0x7000:01, and takes the next 8.
 * 0x1a01 starts at entry 22, which is 0x6010:01, and takes the next 8.
 */
static const ec_pdo_info_t slave_0_pdos[] = {
    {0x16ff, 6, slave_0_pdo_entries + 0}, /* Device Control PDO */
    {0x1602, 6, slave_0_pdo_entries + 6}, /* RxPDO Mapping Terminal 3 */
    {0x1600, 8, slave_0_pdo_entries + 12}, /* RxPDO Mapping Terminal 1 */
    {0x1701, 1, slave_0_pdo_entries + 20}, /* RxPDO Gap after Digital Modules */
    {0x1aff, 7, slave_0_pdo_entries + 21}, /* Device Status PDO */
    {0x1a02, 6, slave_0_pdo_entries + 28}, /* TxPDO Mapping Terminal 3 */
    {0x1a01, 8, slave_0_pdo_entries + 34}, /* TxPDO Mapping Terminal 2 */
    {0x1b01, 1, slave_0_pdo_entries + 42}, /* TxPDO Gap after Digital Modules */
};

/*
 * Sync managers. SM2 is the output direction and carries the three
 * output PDOs. SM3 is the input direction and carries the three
 * input PDOs. The watchdog is enabled on SM2, so the coupler drops
 * the outputs if this process stops cycling.
 */
static const ec_sync_info_t slave_0_syncs[] = {
    {0, EC_DIR_OUTPUT, 0, NULL, EC_WD_DISABLE},
    {1, EC_DIR_INPUT,  0, NULL, EC_WD_DISABLE},
    {2, EC_DIR_OUTPUT, 4, slave_0_pdos + 0, EC_WD_ENABLE},
    {3, EC_DIR_INPUT,  4, slave_0_pdos + 4, EC_WD_DISABLE},
    {0xff}
};

/*
 * Output terminals this program wants an address for. Order is subindex order.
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

/*
 * Input terminals this program wants an address for.
 * 0x6010 is the 750-430. di_offset[i] receives the byte offset of
 * subindex (i+1). wago_io reads di_raw[i] from there.
 */
static const ec_pdo_entry_reg_t di_regs[] = {
    {SLAVE_ALIAS, SLAVE_POSITION, VENDOR_ID, PRODUCT_CODE, 0x6010, 0x01, &di_offset[0], &di_bit[0]},
    {SLAVE_ALIAS, SLAVE_POSITION, VENDOR_ID, PRODUCT_CODE, 0x6010, 0x02, &di_offset[1], &di_bit[1]},
    {SLAVE_ALIAS, SLAVE_POSITION, VENDOR_ID, PRODUCT_CODE, 0x6010, 0x03, &di_offset[2], &di_bit[2]},
    {SLAVE_ALIAS, SLAVE_POSITION, VENDOR_ID, PRODUCT_CODE, 0x6010, 0x04, &di_offset[3], &di_bit[3]},
    {SLAVE_ALIAS, SLAVE_POSITION, VENDOR_ID, PRODUCT_CODE, 0x6010, 0x05, &di_offset[4], &di_bit[4]},
    {SLAVE_ALIAS, SLAVE_POSITION, VENDOR_ID, PRODUCT_CODE, 0x6010, 0x06, &di_offset[5], &di_bit[5]},
    {SLAVE_ALIAS, SLAVE_POSITION, VENDOR_ID, PRODUCT_CODE, 0x6010, 0x07, &di_offset[6], &di_bit[6]},
    {SLAVE_ALIAS, SLAVE_POSITION, VENDOR_ID, PRODUCT_CODE, 0x6010, 0x08, &di_offset[7], &di_bit[7]},
    {}
};

/*
 * 750-631 Incremental Encoder Channel 1 entries.
 * 0x7020:01/02 are RxPDO (Control & Preset Value).
 * 0x6020:01/02 are TxPDO (Status & Counter Value).
 */
static const ec_pdo_entry_reg_t enc_regs[] = {
    {SLAVE_ALIAS, SLAVE_POSITION, VENDOR_ID, PRODUCT_CODE, 0x7020, 0x01, &enc_ctrl_offset, &enc_ctrl_bit},
    {SLAVE_ALIAS, SLAVE_POSITION, VENDOR_ID, PRODUCT_CODE, 0x7020, 0x02, &enc_set_val_offset, &enc_set_val_bit},
    {SLAVE_ALIAS, SLAVE_POSITION, VENDOR_ID, PRODUCT_CODE, 0x6020, 0x01, &enc_status_offset, &enc_status_bit},
    {SLAVE_ALIAS, SLAVE_POSITION, VENDOR_ID, PRODUCT_CODE, 0x6020, 0x02, &enc_count_offset, &enc_count_bit},
    {}
};

int ethercat_init(void)
{
    /*
     * Request the master, describe the coupler, register the outputs
     * and the inputs, and activate. Any failure returns -1. wago_io exits.
     * Offsets are not valid until the registration calls return.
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
        fprintf(stderr, "ERROR: Failed to register output PDO entries\n");
        return -1;
    }

    if (ecrt_domain_reg_pdo_entry_list(domain, di_regs)) {
        fprintf(stderr, "ERROR: Failed to register input PDO entries\n");
        return -1;
    }
    
    if (ecrt_domain_reg_pdo_entry_list(domain, enc_regs)) {
    fprintf(stderr, "ERROR: Failed to register encoder PDO entries\n");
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
    for (int i = 0; i < DI_COUNT; i++) {
        printf("  in[%d]   0x6010:%02d  offset=%u bit=%u\n",
               i, i + 1, di_offset[i], di_bit[i]);
    }
    printf("  enc ctrl  0x7020:01  offset=%u bit=%u\n", enc_ctrl_offset, enc_ctrl_bit);
    printf("  enc set   0x7020:02  offset=%u\n", enc_set_val_offset);
    printf("  enc stat  0x6020:01  offset=%u bit=%u\n", enc_status_offset, enc_status_bit);
    printf("  enc count 0x6020:02  offset=%u\n", enc_count_offset);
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

void ethercat_read_inputs(uint8_t *bits)
{
    /*
     * Read 0x6010:01 through 0x6010:08 into bits[0] through bits[7].
     * bits[i] is 0 or 1. The caller decides what the names mean.
     * This function does not know sensor names.
     */
    for (int i = 0; i < DI_COUNT; i++) {
        bits[i] = EC_READ_BIT(domain_pd + di_offset[i], di_bit[i]) ? 1 : 0;
    }
}

void ethercat_write_encoder(uint8_t ctrl, uint16_t set_val)
{
    /*
     * Write the control byte and the preset value.
     * Bit 2 of ctrl (0x04) tells the module to load set_val.
     * wago_io calls this only when Python has set a non-zero ctrl.
     */
    EC_WRITE_BIT(domain_pd + enc_ctrl_offset, enc_ctrl_bit, (ctrl & 0x04) ? 1 : 0);
    EC_WRITE_U16(domain_pd + enc_set_val_offset, set_val);
}

void ethercat_read_encoder(uint8_t *status, uint16_t *raw_count)
{
    /*
     * Read status and the raw 16-bit counter.
     * The caller (wago_io) copies these into shared memory.
     * Python unwraps the counter into a continuous tick count.
     */
    *status = EC_READ_BIT(domain_pd + enc_status_offset, enc_status_bit) ? 1 : 0;
    *raw_count = EC_READ_U16(domain_pd + enc_count_offset);
}