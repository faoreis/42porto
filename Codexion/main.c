#include "codexion.h"

int main(int argc, char **argv)
{
    t_params params;

    if (argc != 9)
        return (1);

    if (ft_validate_args(argv) == 0 || ft_init_params(argv, &params) == 0)
        return (1);

    return (0);
}