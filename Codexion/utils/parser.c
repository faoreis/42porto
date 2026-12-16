#include "codexion.h"

bool ft_validate_args(char **argv)
{
    int i;
    bool is_valid;

    i = 1;
    is_valid = true;
    while (argv[i] != NULL)
    {
        if (is_valid == false)
            return is_valid;
        
        if (argv[i + 1] == NULL)
            is_valid = ft_is_valid_scheduler(argv[i]);
        else
            is_valid = ft_is_valid_number(argv[i]);

        i++;
    }

    return is_valid;
}

bool ft_is_valid_scheduler(char *str)
{
    if (str == NULL || str[0] == '\0')
        return false;

    if (ft_strcmp(str, "fifo") == 0 || ft_strcmp(str, "edf") == 0)
        return true;

    return false;
}

