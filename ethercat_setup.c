#include "ethercat_setup.h"
#include "config.h"

#include <stdio.h>
#include <string.h>
#include <ecrt.h>

/* ------------------------------------------------------------------------- */
/* Global EtherCAT objects                                                   */
/* ------------------------------------------------------------------------- */

static ec_master_t       *master = NULL;
static ec_domain_t       *domain = NULL;
static ec_slave_config_t *sc     = NULL;
static uint8_t           *domain_pd = NULL;

static unsigned int offset_a = 0, bit_a = 0;
static unsigned int offset_b = 0, bit_b = 0;

/* ------------------------------------------------------------------------- */
/* PDO configuration (from: sudo ethercat cstruct -p 0)                      */
/* ------------------------------------------------------------------------- */

static const ec_pdo_entry_info_t slave_0_pdo_entries[] = {
    /* 0x16ff - Device Control PDO */
    {0xf200, 0x01, 1},  /* K-Bus Cycle Overrun Flag Disable */
    {0xf200, 0x02, 1},  /* Input Process Data Hold Request */
    {0xf200, 0x03, 1},  /* Output Process Data Hold Request */
    {0xf200, 0x04, 1},  /* Output Process Data Clear Request */
    {0x0000, 0x00, 12}, /* Gap */
    {0xf200, 0x05, 16}, /* Diagnostics Control Word */

    /* 0x1600 - Digital output PDO */
    {0x7000, 0x01, 1},  /* Channel 1 (A) */
    {0x7000, 0x02, 1},  /* Channel 2 (B) */
    {0x7000, 0x03, 1},  /* Channel 3 */
    {0x7000, 0x04, 1},  /* Channel 4 */
    {0x7000, 0x05, 1},  /* Channel 5 */
    {0x7000, 0x06, 1},  /* Channel 6 */
    {0x7000, 0x07, 1},  /* Channel 7 */
    {0x7000, 0x08, 1},  /* Channel 8 */

    /* 0x1701 - gap */
    {0x0000, 0x00, 8},

    /* 0x1aff - Device Status PDO */
    {0xf100, 0x01, 1},  /* K-Bus Cycle Overrun Flag */
    {0xf100, 0x02, 1},  /* Input Process Data Hold Ack. */
    {0xf100, 0x03, 1},  /* Output Process Data Hold Ack. */
    {0xf100, 0x04, 1},  /* Output Process Data Clear Ack. */
    {0x0000, 0x00, 11}, /* Gap */
    {0x10f3, 0x04, 1},  /* New Message Available */
    {0xf100, 0x05, 16}, /* Diagnostics Status Word */
};

static const ec_pdo_info_t slave_0_pdos[] = {
    {0x16ff, 6, slave_0_pdo_entries + 0},
    {0x1600, 8, slave_0_pdo_entries + 6},
    {0x1701, 1, slave_0_pdo_entries + 14},
    {0x1aff, 7, slave_0_pdo_entries + 15},
};

static const ec_sync_info_t slave_0_syncs[] = {
    {0, EC_DIR_OUTPUT, 0, NULL, EC_WD_DISABLE},
    {1, EC_DIR_INPUT,  0, NULL, EC_WD_DISABLE},
    {2, EC_DIR_OUTPUT, 3, slave_0_pdos + 0, EC_WD_ENABLE},
    {3, EC_DIR_INPUT,  1, slave_0_pdos + 3, EC_WD_DISABLE},
    {0xff}
};

/* PDO registration for Channel A and Channel B */
static const ec_pdo_entry_reg_t domain_regs[] = {
    {SLAVE_ALIAS, SLAVE_POSITION, VENDOR_ID, PRODUCT_CODE,
     0x7000, 0x01, &offset_a, &bit_a},   /* Channel A */

    {SLAVE_ALIAS, SLAVE_POSITION, VENDOR_ID, PRODUCT_CODE,
     0x7000, 0x03, &offset_b, &bit_b},   /* Channel B */

    {}
};

/* ------------------------------------------------------------------------- */
/* Public functions                                                          */
/* ------------------------------------------------------------------------- */

int ethercat_init(void)
{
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

    printf("EtherCAT initialized successfully\n");
    printf("  Channel A (0x7000:01) → offset %u, bit %u\n", offset_a, bit_a);
    printf("  Channel B (0x7000:02) → offset %u, bit %u\n", offset_b, bit_b);
    printf("  Domain size: %zu bytes\n\n", ecrt_domain_size(domain));

    return 0;
}

void ethercat_shutdown(void)
{
    if (master) {
        ecrt_release_master(master);
        master = NULL;
    }
}

void ethercat_receive_process(void)
{
    ecrt_master_receive(master);
    ecrt_domain_process(domain);
}

void ethercat_queue_send(void)
{
    ecrt_domain_queue(domain);
    ecrt_master_send(master);
}

uint8_t *ethercat_domain_pd(void)      { return domain_pd; }
unsigned int ethercat_offset_a(void)   { return offset_a; }
unsigned int ethercat_bit_a(void)      { return bit_a; }
unsigned int ethercat_offset_b(void)   { return offset_b; }
unsigned int ethercat_bit_b(void)      { return bit_b; }