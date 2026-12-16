#include "codexion.h"

int ft_validate_args(char **argv)
{
    int i;
    int is_valid;

    i = 1;
    is_valid = 1;
    while (argv[i] != NULL)
    {
        if (is_valid == 0)
            return is_valid;
        
        if (argv[i + 1] == NULL)
            is_valid = ft_is_valid_scheduler(argv[i]);
        else
            is_valid = ft_is_valid_number(argv[i]);

        i++;
    }

    return is_valid;
}

int ft_is_valid_scheduler(char *str)
{
    if (str == NULL || str[0] == '\0')
        return 0;

    if (ft_strcmp(str, "fifo") == 0 || ft_strcmp(str, "edf") == 0)
        return 1;

    return 0;
}

